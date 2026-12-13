from flask import Blueprint, jsonify, request
from datetime import datetime
from .db import connect

api = Blueprint("api", __name__, url_prefix="/api")

def error(message, status=400):
    return jsonify({"success": False, "message": message}), status

@api.get("/menu")
def get_menu():
    with connect() as conn:
        rows = conn.execute(
            "SELECT id,name,price,category,emoji FROM menu WHERE active=1 ORDER BY id"
        ).fetchall()
    return jsonify({"success": True, "data": [dict(row) for row in rows]})

@api.get("/dashboard")
def dashboard():
    with connect() as conn:
        order_count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        revenue = conn.execute("SELECT COALESCE(SUM(total),0) FROM orders").fetchone()[0]
        menu_count = conn.execute("SELECT COUNT(*) FROM menu WHERE active=1").fetchone()[0]
        recent = conn.execute(
            "SELECT id,customer,total,status,created_at FROM orders ORDER BY id DESC LIMIT 8"
        ).fetchall()
    return jsonify({
        "success": True,
        "data": {
            "order_count": order_count,
            "revenue": revenue,
            "menu_count": menu_count,
            "recent_orders": [dict(row) for row in recent]
        }
    })

@api.post("/orders")
def create_order():
    payload = request.get_json(silent=True) or {}
    customer = str(payload.get("customer", "")).strip()
    items = payload.get("items", [])

    if not customer:
        return error("請填寫顧客姓名。")
    if not isinstance(items, list) or not items:
        return error("購物車目前是空的。")
    if len(customer) > 50:
        return error("顧客姓名不可超過 50 個字。")

    normalized = {}
    try:
        for item in items:
            item_id = int(item["id"])
            quantity = int(item["quantity"])
            if quantity < 1 or quantity > 99:
                return error("餐點數量需介於 1 到 99。")
            normalized[item_id] = normalized.get(item_id, 0) + quantity
    except (KeyError, TypeError, ValueError):
        return error("訂單餐點資料格式錯誤。")

    with connect() as conn:
        ids = list(normalized.keys())
        placeholders = ",".join("?" for _ in ids)
        rows = conn.execute(
            f"SELECT id,name,price FROM menu WHERE active=1 AND id IN ({placeholders})",
            ids
        ).fetchall()
        menu = {row["id"]: row for row in rows}
        if len(menu) != len(ids):
            return error("部分餐點不存在或已停售。")

        total = sum(menu[item_id]["price"] * qty for item_id, qty in normalized.items())
        cursor = conn.execute(
            "INSERT INTO orders(customer,total,status,created_at) VALUES(?,?,?,?)",
            (customer, total, "已完成", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        order_id = cursor.lastrowid
        for item_id, qty in normalized.items():
            row = menu[item_id]
            conn.execute(
                """INSERT INTO order_items(order_id,menu_id,item_name,price,quantity)
                   VALUES(?,?,?,?,?)""",
                (order_id, item_id, row["name"], row["price"], qty)
            )

    return jsonify({
        "success": True,
        "message": "訂單建立成功",
        "data": {"order_id": order_id, "total": total}
    }), 201

@api.get("/orders")
def get_orders():
    with connect() as conn:
        orders = conn.execute(
            "SELECT id,customer,total,status,created_at FROM orders ORDER BY id DESC"
        ).fetchall()
    return jsonify({"success": True, "data": [dict(row) for row in orders]})

@api.get("/orders/<int:order_id>")
def order_detail(order_id):
    with connect() as conn:
        order = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if not order:
            return error("找不到這筆訂單。", 404)
        items = conn.execute(
            """SELECT menu_id,item_name,price,quantity
               FROM order_items WHERE order_id=?""", (order_id,)
        ).fetchall()
    return jsonify({
        "success": True,
        "data": {"order": dict(order), "items": [dict(row) for row in items]}
    })
