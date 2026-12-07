import platform, sqlite3, sys, statistics, time
sys.path.insert(0, ".")
from timing import load_queries, median_ms
orig = load_queries("queries.sql")["Q4"]
opt = load_queries("queries_optimized.sql")
IDX = "CREATE INDEX idx_order_items_product_covering ON order_items (product_id, order_id, quantity);"
con = sqlite3.connect("shop.db")
print("Python %s, SQLite %s" % (platform.python_version(), sqlite3.sqlite_version))
con.execute("DROP INDEX IF EXISTS idx_order_items_product_covering")
base = sorted(con.execute(orig).fetchall())
def same(sql): return sorted(con.execute(sql).fetchall()) == base
def plan(sql): return [r[3] for r in con.execute("EXPLAIN QUERY PLAN " + sql)]
rows = []
def run(label, sql):
    m, _ = median_ms(con, sql); rows.append((label, m, same(sql), plan(sql)))
run("original", orig); run("rewrite", opt["Q4_rewrite"]); run("NOT IN variant", opt["Q4_notin"])
t0 = time.perf_counter(); con.execute(IDX); build = (time.perf_counter() - t0) * 1000
run("original + covering index", orig); run("rewrite + covering index", opt["Q4_rewrite"]); run("NOT IN + covering index", opt["Q4_notin"])
print("index build: %.0f ms" % build)
for l, m, s, p in rows:
    print("%-28s %8.1f ms  same rows: %s" % (l, m, s))
    for x in p: print("      ", x)
con.execute("DROP INDEX idx_order_items_product_covering"); con.close()
