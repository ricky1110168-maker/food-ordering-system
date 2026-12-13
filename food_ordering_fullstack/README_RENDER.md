# Render 雲端部署指南

## 1. 上傳到 GitHub
1. 解壓縮本專案 ZIP。
2. 在 GitHub 建立一個新的 Repository（可設為 Private）。
3. 將解壓後 `food_ordering_fullstack` 資料夾內的所有檔案上傳到 Repository 根目錄。

## 2. 在 Render 建立網站
1. 登入 Render：https://render.com/
2. 選擇 **New + → Web Service**，連接剛建立的 GitHub Repository。
3. 設定：
   - **Root Directory**：`backend`
   - **Runtime / Language**：`Python 3`
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`gunicorn run:app`
   - **Instance Type**：測試可選 `Free`
4. 按 **Deploy Web Service**，等待部署完成。
5. Render 會提供 `https://你的服務名稱.onrender.com` 公開網址。

## 重要提醒
- 免費 Web Service 閒置 15 分鐘後會休眠，下次開啟可能需要約一分鐘喚醒。
- 本專案使用 SQLite。Render 免費服務的本機檔案系統是暫存的，服務重啟、休眠或重新部署時，訂單資料可能遺失。適合展示與測試，不適合存放真實營業訂單。
- 若要長期保存訂單，應改接持久化資料庫（例如 PostgreSQL），並在正式使用前加入管理員登入及權限控管。
- 不要把密碼、金鑰或其他私人資料上傳到 GitHub。
