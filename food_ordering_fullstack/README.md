# 暖食堂｜前後端分離點餐管理系統

## 架構
- `frontend/`：HTML、CSS、JavaScript，負責 Dashboard、菜單、購物車互動。
- `backend/`：Python Flask REST API，負責菜單、訂單及資料驗證。
- SQLite：儲存菜單、訂單及訂單明細。

## API
| 方法 | 路徑 | 用途 |
|---|---|---|
| GET | `/api/menu` | 取得餐點菜單 |
| GET | `/api/dashboard` | 取得 Dashboard 統計 |
| POST | `/api/orders` | 建立訂單 |
| GET | `/api/orders` | 取得訂單列表 |
| GET | `/api/orders/<id>` | 取得單筆訂單及明細 |

建立訂單 JSON 範例：
```json
{
  "customer": "王小明",
  "items": [
    {"id": 1, "quantity": 2},
    {"id": 6, "quantity": 1}
  ]
}
```

## 啟動方式
1. 安裝 Python 3.10 或更新版本。
2. 在 `backend` 資料夾開啟終端機。
3. 執行 `python -m pip install -r requirements.txt`。
4. 執行 `python run.py`。
5. 瀏覽器開啟 `http://127.0.0.1:5000`。

Flask 會提供前端靜態檔案及 `/api` API，因此本機開發不需要額外啟動另一個前端伺服器。
訂單會存入 `backend/restaurant.db`。購物車目前存在瀏覽器頁面記憶體中，重新整理會清空。
此範例為教學專案，未串接真實金流或登入權限。公開部署前應關閉 debug、設定安全金鑰並加上管理者驗證。
