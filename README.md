# 羽球心理戰

## 跨裝置同樂

在一台電腦安裝 Python 3.12，於專案目錄執行以下指令，並保持伺服器運作。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python server.py
```

Windows 請將 `.venv/bin/python` 換成 `.venv\Scripts\python.exe`。

1. 所有裝置連上同一個可互通的 Wi-Fi。
2. 用瀏覽器開啟電腦的區域網路網址，例如電腦 IP 為 192.168.1.20 時，開啟 `http://192.168.1.20:8000/`。必要時允許私人網路連入 TCP 8000。
3. 房主建立房間，其他玩家輸入六碼房號。各自選邊，房主開始比賽。

直接開啟 HTML、GitHub Pages 或 Python http.server 只支援同一瀏覽器的分頁模式。

## 不同網路

選用支援 Python 與 WebSocket 的主機，安裝 requirements.txt 並執行 `python3 server.py`。使用單一執行個體，房間存在記憶體，房主離線或服務重啟就會關閉。可用 HOST 和 PORT 環境變數設定監聽位址與連接埠。使用 HTTPS，反向代理需保留原始 Host 並轉送 /rooms/ 的 WebSocket 升級請求。所有玩家開啟同一個 HTTPS 網址。房號僅供加入，沒有帳號驗證，建議限可信任的玩家使用，公開部署前請加上存取限制。
