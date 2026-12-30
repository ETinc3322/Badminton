"""Single-process relay for Badminton rooms."""
import asyncio
import json
import os
from pathlib import Path

from aiohttp import WSMsgType, web

rooms = {}


async def index(request):
    html = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
    return web.Response(text=html.replace('<html lang="zh-Hant">', '<html lang="zh-Hant" data-online>'),
                        content_type="text/html", headers={"Cache-Control": "no-store"})


async def room(request):
    if request.headers.get("Origin") not in ("http://" + request.host, "https://" + request.host):
        raise web.HTTPForbidden()
    code = request.match_info["code"]
    hosting = request.match_info["role"] == "host"
    ws = web.WebSocketResponse(heartbeat=20, max_msg_size=131072)
    await ws.prepare(request)
    if hosting and code in rooms:
        await ws.close(code=4001)
        return ws
    if hosting:
        rooms[code] = (ws, set())
    if code not in rooms:
        await ws.close(code=4004)
        return ws
    host, guests = rooms[code]
    if not hosting:
        guests.add(ws)
    try:
        if hosting:
            await ws.send_json({"type": "READY"})
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                break
            try:
                data = json.loads(msg.data)
            except (ValueError, RecursionError):
                break
            if not isinstance(data, dict):
                break
            kind = data.get("type")
            if hosting and kind == "MATCH":
                await asyncio.gather(*(peer.send_str(msg.data) for peer in guests),
                                     return_exceptions=True)
            elif not hosting and kind in ("JOIN", "ANSWER") and not host.closed:
                await host.send_str(msg.data)
    finally:
        if hosting:
            del rooms[code]
            await asyncio.gather(*(peer.close(code=4000) for peer in guests),
                                 return_exceptions=True)
        else:
            guests.discard(ws)
    return ws


app = web.Application()
app.router.add_get("/", index)
app.router.add_get("/index.html", index)
app.router.add_get(r"/rooms/{code:[A-Z2-9]{6}}/{role:host|guest}", room)

if __name__ == "__main__":
    web.run_app(app, host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")))
