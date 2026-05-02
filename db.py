import os
import sqlite3
from datetime import datetime

from config import DB_PATH, DEFAULT_LANGUAGE


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                name TEXT,
                language TEXT
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                price INTEGER NOT NULL,
                stock INTEGER NOT NULL,
                category TEXT NOT NULL,
                photo TEXT
            );

            CREATE TABLE IF NOT EXISTS cart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                UNIQUE(user_id, product_id)
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                total_price INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        seed_products(conn)
        fill_missing_product_photos(conn)


def seed_products(conn):
    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count:
        return

    products = [
        ("Куртка зимняя", "Теплая куртка для холодной погоды.", 450, 12, "clothes", PRODUCT_PHOTOS["Куртка зимняя"]),
        ("Худи oversize", "Мягкое худи на каждый день.", 180, 25, "clothes", PRODUCT_PHOTOS["Худи oversize"]),
        ("Кроссовки", "Удобные кроссовки для прогулок.", 260, 18, "clothes", PRODUCT_PHOTOS["Кроссовки"]),
        ("iPhone 15", "Смартфон Apple с отличной камерой.", 9300, 5, "electronics", PRODUCT_PHOTOS["iPhone 15"]),
        ("Samsung Galaxy S24", "Флагманский смартфон Samsung.", 8200, 7, "electronics", PRODUCT_PHOTOS["Samsung Galaxy S24"]),
        ("Наушники Bluetooth", "Беспроводные наушники с чистым звуком.", 320, 30, "electronics", PRODUCT_PHOTOS["Наушники Bluetooth"]),
        ("Рюкзак", "Городской рюкзак для учебы и работы.", 140, 20, "other", PRODUCT_PHOTOS["Рюкзак"]),
        ("Термокружка", "Держит напиток горячим несколько часов.", 90, 40, "other", PRODUCT_PHOTOS["Термокружка"]),
    ]
    conn.executemany(
        """
        INSERT INTO products (name, description, price, stock, category, photo)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        products,
    )


PRODUCT_PHOTOS = {
    "Куртка зимняя": "https://placehold.co/800x600/png?text=Winter+Jacket",
    "Худи oversize": "https://placehold.co/800x600/png?text=Oversize+Hoodie",
    "Кроссовки": "https://placehold.co/800x600/png?text=Sneakers",
    "iPhone 15": "https://placehold.co/800x600/png?text=iPhone+15",
    "Samsung Galaxy S24": "https://placehold.co/800x600/png?text=Samsung+Galaxy+S24",
    "Наушники Bluetooth": "https://placehold.co/800x600/png?text=Bluetooth+Headphones",
    "Рюкзак": "https://placehold.co/800x600/png?text=Backpack",
    "Термокружка": "https://placehold.co/800x600/png?text=Thermo+Mug",
}


def fill_missing_product_photos(conn):
    for name, photo in PRODUCT_PHOTOS.items():
        conn.execute(
            "UPDATE products SET photo = ? WHERE name = ? AND (photo IS NULL OR photo = '')",
            (photo, name),
        )


def upsert_user(telegram_id, name, language=None):
    with get_connection() as conn:
        if language:
            conn.execute(
                """
                INSERT INTO users (telegram_id, name, language)
                VALUES (?, ?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET
                    name = excluded.name,
                    language = excluded.language
                """,
                (telegram_id, name, language),
            )
        else:
            conn.execute(
                """
                INSERT INTO users (telegram_id, name)
                VALUES (?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET name = excluded.name
                """,
                (telegram_id, name),
            )


def set_user_language(telegram_id, language):
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET language = ? WHERE telegram_id = ?",
            (language, telegram_id),
        )


def get_user(telegram_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,),
        ).fetchone()


def get_language(telegram_id):
    user = get_user(telegram_id)
    return user["language"] if user and user["language"] else DEFAULT_LANGUAGE


def get_products_by_category(category):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM products WHERE category = ? ORDER BY id",
            (category,),
        ).fetchall()


def get_product(product_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,),
        ).fetchone()


def get_all_products():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products ORDER BY id").fetchall()


def get_products_by_ids(product_ids):
    if not product_ids:
        return []
    placeholders = ",".join("?" for _ in product_ids)
    with get_connection() as conn:
        rows = conn.execute(
            f"SELECT * FROM products WHERE id IN ({placeholders})",
            product_ids,
        ).fetchall()
    by_id = {row["id"]: row for row in rows}
    return [by_id[product_id] for product_id in product_ids if product_id in by_id]


def search_products(query):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT * FROM products
            WHERE LOWER(name) LIKE LOWER(?)
               OR LOWER(description) LIKE LOWER(?)
               OR LOWER(category) LIKE LOWER(?)
            ORDER BY name
            """,
            (f"%{query}%", f"%{query}%", f"%{query}%"),
        ).fetchall()


def add_product(name, description, price, stock, category, photo):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO products (name, description, price, stock, category, photo)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, description, price, stock, category, photo),
        )
        return cursor.lastrowid


def add_to_cart(telegram_id, product_id, quantity=1):
    with get_connection() as conn:
        user = conn.execute(
            "SELECT id FROM users WHERE telegram_id = ?",
            (telegram_id,),
        ).fetchone()
        if not user:
            return
        conn.execute(
            """
            INSERT INTO cart (user_id, product_id, quantity)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, product_id)
            DO UPDATE SET quantity = quantity + excluded.quantity
            """,
            (user["id"], product_id, quantity),
        )


def get_cart(telegram_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT cart.id, cart.quantity, products.name, products.price, products.id AS product_id
            FROM cart
            JOIN users ON users.id = cart.user_id
            JOIN products ON products.id = cart.product_id
            WHERE users.telegram_id = ?
            ORDER BY cart.id
            """,
            (telegram_id,),
        ).fetchall()


def clear_cart(telegram_id):
    with get_connection() as conn:
        conn.execute(
            """
            DELETE FROM cart
            WHERE user_id = (SELECT id FROM users WHERE telegram_id = ?)
            """,
            (telegram_id,),
        )


def create_order(telegram_id, product_name, quantity, total_price, status="paid"):
    with get_connection() as conn:
        user = conn.execute(
            "SELECT id FROM users WHERE telegram_id = ?",
            (telegram_id,),
        ).fetchone()
        if not user:
            raise ValueError("User does not exist")
        cursor = conn.execute(
            """
            INSERT INTO orders (user_id, product, quantity, total_price, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user["id"], product_name, quantity, total_price, status, datetime.now().isoformat(timespec="seconds")),
        )
        return cursor.lastrowid


def get_orders():
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT orders.*, users.telegram_id, users.name
            FROM orders
            JOIN users ON users.id = orders.user_id
            ORDER BY orders.id DESC
            """
        ).fetchall()


def get_order(order_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT orders.*, users.telegram_id, users.name, users.language
            FROM orders
            JOIN users ON users.id = orders.user_id
            WHERE orders.id = ?
            """,
            (order_id,),
        ).fetchone()


def delete_order(order_id):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        return cursor.rowcount > 0


def cancel_order(order_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE orders SET status = 'cancelled' WHERE id = ?",
            (order_id,),
        )
        return cursor.rowcount > 0
