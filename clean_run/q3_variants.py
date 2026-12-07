"""Q3 interpretation check: how many customers are above 'the average customer' under three readings.
Run from this folder:  python q3_variants.py   (uses shop.db)"""
import sqlite3

con = sqlite3.connect("shop.db")
n_customers = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]


def spend_rows(exclude_cancelled):
    where = "o.order_date >= '2025-01-01' AND o.order_date < '2026-01-01'"
    if exclude_cancelled:
        where += " AND o.status <> 'cancelled'"
    return con.execute(
        "SELECT o.customer_id, SUM(oi.quantity * oi.unit_price_cents) "
        "FROM orders o JOIN order_items oi ON oi.order_id = o.order_id "
        "WHERE %s GROUP BY o.customer_id" % where
    ).fetchall()


for label, excl, avg_over_all in [
    ("A) cancelled excluded, average over buyers (Claude's reading, = Q3 in queries.sql)", True, False),
    ("B) cancelled excluded, average over all customers", True, True),
    ("C) cancelled included, average over buyers", False, False),
]:
    rows = spend_rows(excl)
    total = sum(r[1] for r in rows)
    avg = total / (n_customers if avg_over_all else len(rows))
    above = sum(1 for r in rows if r[1] > avg)
    print("%s\n   buyers=%d  customers=%d  average=%.2f  customers above average=%d\n"
          % (label, len(rows), n_customers, avg / 100, above))
