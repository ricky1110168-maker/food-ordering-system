import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "restaurant.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                category TEXT NOT NULL,
                emoji TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                total INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT '已完成',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                menu_id INTEGER,
                item_name TEXT NOT NULL,
                price INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id)
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM menu").fetchone()[0]
        if count == 0:
            seed = [
                (1, "雞腿飯", 100, "主餐", "🍗"),
                (2, "排骨飯", 90, "主餐", "🍱"),
                (3, "牛肉麵", 120, "主餐", "🍜"),
                (4, "雞塊", 50, "點心", "🍗"),
                (5, "薯條", 40, "點心", "🍟"),
                (6, "紅茶", 30, "飲料", "🧋"),
                (7, "奶茶", 40, "飲料", "🥤"),
                (8, "布丁", 35, "甜點", "🍮"),
            ]
            conn.executemany(
                "INSERT INTO menu(id,name,price,category,emoji) VALUES(?,?,?,?,?)",
                seed
            )
