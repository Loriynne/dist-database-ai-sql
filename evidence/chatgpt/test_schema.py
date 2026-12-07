import sqlite3
from pathlib import Path

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")

schema = Path(__file__).with_name("schema_chatgpt.sql")
conn.executescript(schema.read_text(encoding="utf-8"))

tests = [
    (
        "NOT NULL constraint",
        "INSERT INTO customers (email) VALUES ('test@example.com')"
    ),
    (
        "Negative product price",
        """INSERT INTO products
        (product_name, unit_price, stock_quantity)
        VALUES ('Test', -100, 10)"""
    ),
    (
        "Negative stock quantity",
        """INSERT INTO products
        (product_name, unit_price, stock_quantity)
        VALUES ('Test', 100, -5)"""
    ),
    (
        "Invalid customer foreign key",
        "INSERT INTO orders (customer_id) VALUES (99999)"
    ),
    (
        "Invalid order status",
        """INSERT INTO orders (customer_id, status)
        VALUES (1, 'Invalid')"""
    ),
    (
        "Invalid order item quantity",
        """INSERT INTO order_items
        (order_id, product_id, quantity, unit_price)
        VALUES (1, 1, 0, 100)"""
    )
]

# Insert valid records for constraint testing
conn.execute("""
    INSERT INTO customers
    (customer_id, first_name, last_name, email)
    VALUES (1, 'Test', 'Customer', 'valid@example.com')
""")

conn.execute("""
    INSERT INTO products
    (product_id, product_name, unit_price, stock_quantity)
    VALUES (1, 'Test Product', 100, 10)
""")

conn.execute("""
    INSERT INTO orders (order_id, customer_id)
    VALUES (1, 1)
""")

for name, sql in tests:
    try:
        conn.execute(sql)
        print(f"FAIL: {name}")
    except sqlite3.IntegrityError as e:
        print(f"PASS: {name} - {e}")

conn.close()