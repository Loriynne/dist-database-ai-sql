"""Test the six queries of the fresh Claude run.

Part 1: a tiny hand-made database; the right answers were worked out by hand first.
Part 2: the full database against an independent plain-Python calculation.
"""
import re
import sqlite3
import sys
from collections import defaultdict


def load_queries(path):
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^-- (Q\d\w*)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def build_tiny():
    con = sqlite3.connect(":memory:")
    con.executescript(open("schema.sql", encoding="utf-8").read())
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?)", [
        (1, "Ana", "A", "a@x.com", None, "2022-01-01 00:00:00"),
        (2, "Bob", "B", "b@x.com", None, "2022-01-01 00:00:00"),
        (3, "Cy", "C", "c@x.com", None, "2022-01-01 00:00:00"),
        (4, "Dee", "D", "d@x.com", None, "2022-01-01 00:00:00"),     # never orders
    ])
    con.executemany("INSERT INTO addresses VALUES (?,?,?,?,?,?,?)", [
        (1, 1, "1 St", "Toronto", "ON", "11111", "CA"),
        (2, 2, "2 St", "Austin", "TX", "22222", "US"),
        (3, 3, "3 St", "Toronto", "ON", "33333", "CA"),
        (4, 4, "4 St", "Lisbon", None, "44444", "PT"),
    ])
    con.executemany("INSERT INTO categories VALUES (?,?)", [(1, "Office"), (2, "Books"), (3, "Home")])
    con.executemany("INSERT INTO products VALUES (?,?,?,?,?,?,?,?)", [
        (1, 1, "S1", "Pen", None, 200, 10, 1),
        (2, 2, "S2", "Book", None, 1000, 10, 1),
        (3, 3, "S3", "Lamp", None, 3000, 10, 1),
    ])
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", [
        (1, 1, 1, "2025-01-15 10:00:00", "delivered"),   # Ana, 10 pens = 20.00
        (2, 1, 1, "2025-12-31 23:30:00", "delivered"),   # Ana, 1 lamp = 30.00 (last moment of 2025)
        (3, 2, 2, "2026-01-01 00:30:00", "delivered"),   # Bob, 10 books = 100.00 (2026, outside 2025)
        (4, 3, 3, "2025-01-20 10:00:00", "cancelled"),   # Cy, 2 lamps = 60.00 cancelled
        (5, 3, 3, "2025-02-10 10:00:00", "delivered"),   # Cy, 1 book = 10.00
    ])
    con.executemany("INSERT INTO order_items VALUES (?,?,?,?)", [
        (1, 1, 10, 200), (2, 3, 1, 3000), (3, 2, 10, 1000), (4, 3, 2, 3000), (5, 2, 1, 1000),
    ])
    return con


def check(name, got, want):
    ok = got == want
    print("%-36s %s" % (name, "PASS" if ok else "FAIL"))
    if not ok:
        print("   got :", got)
        print("   want:", want)
    return ok


def main(path="queries.sql"):
    Q = load_queries(path)
    ok = True

    t = build_tiny()
    run = lambda con, q: con.execute(Q[q]).fetchall()
    print("== tiny database ==")
    ok &= check("Q1 newest first, shipping city", [(r[0], r[4]) for r in run(t, "Q1")],
                [(3, "Austin"), (2, "Toronto"), (5, "Toronto"), (4, "Toronto"), (1, "Toronto")])
    # 2025, not cancelled: orders 1 (20.00), 2 (30.00), 5 (10.00), all shipped to Canada.
    ok &= check("Q2 country, orders, revenue", run(t, "Q2"), [("CA", 3, 60.0)])
    # Buyers in 2025 (not cancelled): Ana 50.00, Cy 10.00; average 30.00 -> Ana only.
    ok &= check("Q3 above-average spenders", [r[0] for r in run(t, "Q3")], [1])
    # Units, cancelled excluded: Book 11, Pen 10, Lamp 1.
    ok &= check("Q4 best sellers", [(r[1], r[3]) for r in run(t, "Q4")], [("Book", 11), ("Pen", 10), ("Lamp", 1)])
    ok &= check("Q5 months 2025", run(t, "Q5"), [("2025-01", 1), ("2025-02", 1), ("2025-12", 1)])
    ok &= check("Q6 never ordered", [r[0] for r in run(t, "Q6")], [4])

    print("== full database ==")
    con = sqlite3.connect("shop.db")
    cust = {r[0]: r for r in con.execute("SELECT * FROM customers")}
    addr = {r[0]: r for r in con.execute("SELECT * FROM addresses")}
    prod = {r[0]: r for r in con.execute("SELECT * FROM products")}
    cat = {r[0]: r[1] for r in con.execute("SELECT * FROM categories")}
    orders = con.execute("SELECT order_id, customer_id, shipping_address_id, order_date, status FROM orders").fetchall()
    items = con.execute("SELECT order_id, product_id, quantity, unit_price_cents FROM order_items").fetchall()
    total = defaultdict(int)
    for oid, pid, q, u in items:
        total[oid] += q * u

    top = sorted(orders, key=lambda o: (o[3], o[0]), reverse=True)[:10]
    ok &= check("Q1 vs python", [(r[0], r[4]) for r in run(con, "Q1")], [(o[0], addr[o[2]][3]) for o in top])

    in25 = [o for o in orders if "2025-01-01" <= o[3] < "2026-01-01" and o[4] != "cancelled"]
    agg = defaultdict(lambda: [0, 0])
    for o in in25:
        a = agg[addr[o[2]][6]]
        a[0] += 1
        a[1] += total[o[0]]
    got = sorted((r[0], r[1], round(r[2] * 100)) for r in run(con, "Q2"))
    ok &= check("Q2 vs python", got, sorted((k, v[0], v[1]) for k, v in agg.items()))

    spent = defaultdict(int)
    for o in in25:
        spent[o[1]] += total[o[0]]
    avg = sum(spent.values()) / len(spent)
    want3 = sorted((c for c, s in spent.items() if s > avg), key=lambda c: (-spent[c], c))
    got3 = [r[0] for r in run(con, "Q3")]
    ok &= check("Q3 vs python (set of customers)", sorted(got3), sorted(want3))

    live = {o[0] for o in orders if o[4] != "cancelled"}
    qty = defaultdict(int)
    for oid, pid, q, _ in items:
        if oid in live:
            qty[pid] += q
    want4 = sorted(qty, key=lambda p: (-qty[p], p))[:10]
    ok &= check("Q4 vs python", [r[0] for r in run(con, "Q4")], want4)
    ok &= check("Q4 category names", [r[2] for r in run(con, "Q4")], [cat[prod[p][1]] for p in want4])

    months = defaultdict(int)
    for o in in25:
        months[o[3][:7]] += 1
    ok &= check("Q5 vs python", run(con, "Q5"), sorted(months.items()))

    ordered = {o[1] for o in orders}
    ok &= check("Q6 vs python", [r[0] for r in run(con, "Q6")], sorted(set(cust) - ordered))
    print("ALL PASS" if ok else "SOME FAILED")


if __name__ == "__main__":
    main(*sys.argv[1:])
