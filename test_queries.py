"""Test the six queries.

Part 1: a tiny hand-made database where the right answers are known by hand.
Part 2: the full database, compared with an independent pure-Python calculation.
"""
import re
import sqlite3
from collections import defaultdict


def load_queries(path):
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^-- (Q\d)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def build_tiny():
    con = sqlite3.connect(":memory:")
    con.executescript(open("schema.sql", encoding="utf-8").read())
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)", [
        (1, "Ana", "A", "a@x", None, "Toronto", "Canada", "2022-01-01"),
        (2, "Bob", "B", "b@x", None, "Austin", "USA", "2022-01-01"),
        (3, "Cy", "C", "c@x", None, "Toronto", "Canada", "2022-01-01"),
        (4, "Dee", "D", "d@x", None, "Lisbon", "Portugal", "2022-01-01"),   # never orders
    ])
    con.executemany("INSERT INTO products VALUES (?,?,?,?,?)", [
        (1, "Pen", "Office", 2.0, 10), (2, "Book", "Books", 10.0, 10), (3, "Lamp", "Home", 30.0, 10),
    ])
    # order_id, customer, date, status, shipped, total
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", [
        (1, 1, "2025-01-15", "delivered", "2025-01-16", 20.0),    # Ana 20
        (2, 1, "2025-12-31", "delivered", "2026-01-02", 30.0),    # Ana 30  (last day of 2025)
        (3, 2, "2026-01-01", "delivered", "2026-01-02", 100.0),   # Bob, 2026 (outside 2025)
        (4, 3, "2025-01-20", "cancelled", None, 60.0),            # Cy cancelled 60
        (5, 3, "2025-02-10", "delivered", "2025-02-11", 10.0),    # Cy 10
    ])
    con.executemany("INSERT INTO order_items VALUES (?,?,?,?)", [
        (1, 1, 10, 2.0), (2, 3, 1, 30.0), (3, 2, 10, 10.0), (4, 3, 2, 30.0), (5, 2, 1, 10.0),
    ])
    return con


def run(con, sql):
    return con.execute(sql).fetchall()


def check(name, got, want):
    ok = got == want
    print("%-34s %s" % (name, "PASS" if ok else "FAIL"))
    if not ok:
        print("   got :", got)
        print("   want:", want)
    return ok


def main(path="queries_original.sql"):
    Q = load_queries(path)
    ok = True

    # ---------- Part 1: tiny database, answers worked out by hand ----------
    t = build_tiny()
    print("== tiny database ==")
    ok &= check("Q1 newest order first", [r[0] for r in run(t, Q["Q1"])], [3, 2, 5, 4, 1])
    # 2025 by country: Canada = orders 1,2,4,5 -> 4 orders; order 4 (60.00) is cancelled and is the ambiguity.
    got2 = {r[0]: (r[1], r[2]) for r in run(t, Q["Q2"])}
    want2 = {"Canada": (3, 60.0)} if "cancelled" in Q["Q2"] else {"Canada": (4, 120.0)}
    ok &= check("Q2 country totals 2025", got2, want2)
    # Q3 buyers in 2025: Ana 50, Cy 70 (with cancelled) or 10 (without). Avg buyers-only.
    got3 = [r[0] for r in run(t, Q["Q3"])]
    want3 = [3] if "cancelled" not in Q["Q3"] else [1]
    ok &= check("Q3 above-average spenders", got3, want3)
    # Units: Book 10+1 = 11, Pen 10, Lamp 1 (3 if cancelled order 4 is counted) -> Book first.
    ok &= check("Q4 best seller by quantity", run(t, Q["Q4"])[0][:3], (2, "Book", "Books"))
    got5 = run(t, Q["Q5"])
    ok &= check("Q5 months of 2025, no cancelled", got5, [("2025-01", 1), ("2025-02", 1), ("2025-12", 1)])
    ok &= check("Q6 never ordered", [r[0] for r in run(t, Q["Q6"])], [4])

    # ---------- Part 2: full database vs independent Python ----------
    print("== full database ==")
    con = sqlite3.connect("shop.db")
    cust = {r[0]: r for r in con.execute("SELECT * FROM customers")}
    orders = con.execute("SELECT order_id, customer_id, order_date, status, total_amount FROM orders").fetchall()
    items = con.execute("SELECT order_id, product_id, quantity FROM order_items").fetchall()
    prod = {r[0]: r for r in con.execute("SELECT * FROM products")}

    top = sorted(orders, key=lambda o: (o[2], o[0]), reverse=True)[:10]
    ok &= check("Q1 vs python", [r[0] for r in run(con, Q["Q1"])], [o[0] for o in top])

    in25 = [o for o in orders if "2025-01-01" <= o[2] < "2026-01-01"]
    use = [o for o in in25 if o[3] != "cancelled"] if "cancelled" in Q["Q2"] else in25
    agg = defaultdict(lambda: [0, 0.0])
    for o in use:
        a = agg[cust[o[1]][6]]
        a[0] += 1
        a[1] += o[4]
    got = {r[0]: (r[1], round(r[2], 2)) for r in run(con, Q["Q2"])}
    ok &= check("Q2 vs python", got, {k: (v[0], round(v[1], 2)) for k, v in agg.items()})

    spent = defaultdict(float)
    for o in use if "cancelled" in Q["Q3"] else in25:
        spent[o[1]] += o[4]
    avg = sum(spent.values()) / len(spent)
    want = sorted([c for c, s in spent.items() if s > avg], key=lambda c: (-spent[c], c))
    ok &= check("Q3 vs python", [r[0] for r in run(con, Q["Q3"])], want)

    skip_cancelled4 = "<> 'cancelled'" in Q["Q4"]
    live = {o[0] for o in orders if o[3] != "cancelled"}
    qty = defaultdict(int)
    for oid, pid, q in items:
        if not skip_cancelled4 or oid in live:
            qty[pid] += q
    want4 = sorted(qty, key=lambda p: (-qty[p], p))[:10]
    ok &= check("Q4 vs python", [r[0] for r in run(con, Q["Q4"])], want4)

    months = defaultdict(int)
    for o in in25:
        if o[3] != "cancelled":
            months[o[2][:7]] += 1
    ok &= check("Q5 vs python", run(con, Q["Q5"]), sorted(months.items()))

    ordered = {o[1] for o in orders}
    ok &= check("Q6 vs python", [r[0] for r in run(con, Q["Q6"])], sorted(set(cust) - ordered))
    print("ALL PASS" if ok else "SOME FAILED")


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:])
