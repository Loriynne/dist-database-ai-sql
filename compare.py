"""Compare original vs rewrites vs rewrites + index for Q6.

Checks that every version returns the same rows, saves EXPLAIN QUERY PLAN,
and reports the median of 4 runs (first of 5 discarded) in milliseconds.
"""
import platform
import shutil
import sqlite3

from timing import load_queries, median_ms

INDEX = "CREATE INDEX idx_orders_customer ON orders(customer_id)"

orig = load_queries("queries_final.sql")["Q6"]
opt = load_queries("queries_optimized.sql")
versions = [
    ("original (NOT EXISTS)", orig, False),
    ("original + index", orig, True),
    ("rewrite NOT IN", opt["Q6_notin"], False),
    ("rewrite NOT IN + index", opt["Q6_notin"], True),
    ("rewrite LEFT JOIN", opt["Q6_leftjoin"], False),
    ("rewrite LEFT JOIN + index", opt["Q6_leftjoin"], True),
]

shutil.copy("shop.db", "shop_indexed.db")
idx = sqlite3.connect("shop_indexed.db")
idx.execute(INDEX)
idx.commit()
idx.close()
plain = sqlite3.connect("shop.db")
indexed = sqlite3.connect("shop_indexed.db")

reference = sorted(plain.execute(orig).fetchall())
print("Python %s, SQLite %s" % (platform.python_version(), sqlite3.sqlite_version))
print("reference rows:", len(reference))
print()
for name, sql, use_index in versions:
    con = indexed if use_index else plain
    same = sorted(con.execute(sql).fetchall()) == reference
    med, _ = median_ms(con, sql)
    print("%-28s same rows: %-5s median %9.1f ms" % (name, same, med))
    for row in con.execute("EXPLAIN QUERY PLAN " + sql):
        print("      ", row[3])
