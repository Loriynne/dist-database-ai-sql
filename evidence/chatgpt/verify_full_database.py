import sqlite3
from pathlib import Path
from collections import defaultdict
from decimal import Decimal

folder = Path(__file__).resolve().parent
root = folder.parent.parent

db_path = root / "shop.db"
conn = sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)

customers = {
    r[0]: r
    for r in conn.execute("""
        SELECT customer_id, first_name, last_name,
               email, city, country
        FROM customers
    """)
}

products = {
    r[0]: r
    for r in conn.execute("""
        SELECT product_id, name, category
        FROM products
    """)
}

orders = list(conn.execute("""
    SELECT order_id, customer_id, order_date,
           status, total_amount
    FROM orders
"""))

# Q1: Ten most recent orders
recent = sorted(
    orders,
    key=lambda r: (r[2], r[0]),
    reverse=True
)[:10]

q1 = [
    (r[0], r[2], customers[r[1]][1],
     customers[r[1]][2], customers[r[1]][4])
    for r in recent
]

# Q2: Orders and revenue by country
countries = defaultdict(lambda: [0, Decimal("0")])

# Q3: Customer spending
spending = defaultdict(lambda: Decimal("0"))

# Q5: Monthly order counts
months = defaultdict(int)

active_customers = set()
valid_orders = set()

for oid, cid, date, status, total in orders:
    active_customers.add(cid)

    if status != "cancelled":
        valid_orders.add(oid)

        if date.startswith("2025-"):
            country = customers[cid][5]

            countries[country][0] += 1
            countries[country][1] += Decimal(str(total))

            spending[cid] += Decimal(str(total))
            months[date[:7]] += 1

q2 = [
    (country, values[0], round(float(values[1]), 2))
    for country, values in countries.items()
]

average = sum(spending.values()) / len(spending)

q3 = [
    (cid, customers[cid][1], customers[cid][2],
     round(float(total), 2))
    for cid, total in spending.items()
    if total > average
]

# Q4: Top ten products by quantity
quantities = defaultdict(int)

for oid, pid, quantity in conn.execute("""
    SELECT order_id, product_id, quantity
    FROM order_items
"""):
    if oid in valid_orders:
        quantities[pid] += quantity

top_products = sorted(
    quantities.items(),
    key=lambda r: (-r[1], r[0])
)[:10]

q4 = [
    (pid, products[pid][1], products[pid][2], qty)
    for pid, qty in top_products
]

q5 = sorted(months.items())

# Q6: Customers who have never ordered
q6 = [
    (cid, r[1], r[2], r[3])
    for cid, r in customers.items()
    if cid not in active_customers
]

expected = [q1, q2, q3, q4, q5, q6]

queries = [
    q.strip()
    for q in (
        folder / "queries_final_chatgpt.sql"
    ).read_text(encoding="utf-8").split(";")
    if q.strip()
]

passed = 0

for i, query in enumerate(queries):
    actual = conn.execute(query).fetchall()

    if i + 1 in (1, 4, 5):
        success = actual == expected[i]
    else:
        success = sorted(actual) == sorted(expected[i])

    print(f"Q{i + 1}: {'PASS' if success else 'FAIL'}")
    print("Expected rows:", len(expected[i]))
    print("Actual rows:", len(actual))

    if success:
        passed += 1

print(f"\nTotal passed: {passed}/{len(queries)}")

conn.close()
