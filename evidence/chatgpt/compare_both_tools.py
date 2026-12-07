import sqlite3
import time
import statistics
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
root = folder.parent.parent

# Protect the original common database.
source = sqlite3.connect(
    (root / "shop.db").as_uri() + "?mode=ro",
    uri=True
)

conn = sqlite3.connect(":memory:")
source.backup(conn)
source.close()

# Original common baseline query.
original = """
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
ORDER BY c.customer_id;
"""

# Load Claude's exact SQL rewrites.
claude_sql = (
    root / "queries_optimized.sql"
).read_text(encoding="utf-8")

# Remove SQL comment lines before splitting.
claude_sql = "\n".join(
    line for line in claude_sql.splitlines()
    if not line.strip().startswith("--")
)

claude_queries = [
    q.strip()
    for q in claude_sql.split(";")
    if q.strip()
]

not_in = claude_queries[0]
left_join = claude_queries[1]

# Load ChatGPT's recommendation.
chatgpt_queries = [
    q.strip()
    for q in (
        folder / "queries_optimized_chatgpt.sql"
    ).read_text(encoding="utf-8").split(";")
    if q.strip()
]

chatgpt_optimized = chatgpt_queries[0]
index_sql = chatgpt_queries[1]

extra_indexes = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'index' AND sql IS NOT NULL
""").fetchall()

print("CHATGPT VS CLAUDE - CONTROLLED COMPARISON")
print("Python version:", sys.version.split()[0])
print("SQLite version:", sqlite3.sqlite_version)
print("Database: Same in-memory copy")
print("Method: 5 runs, first discarded, median of 4")
print("Additional indexes before testing:", extra_indexes)

if extra_indexes:
    raise RuntimeError("Baseline database contains extra indexes.")

results = []


def benchmark(label, query, expected=None):

    print("\n" + "=" * 60)
    print(label)
    print("=" * 60)

    print("Execution plan:")

    for row in conn.execute("EXPLAIN QUERY PLAN " + query):
        print(row)

    timings = []

    for run in range(5):
        start = time.perf_counter()
        rows = conn.execute(query).fetchall()
        elapsed = (time.perf_counter() - start) * 1000
        timings.append(elapsed)

    median = statistics.median(timings[1:])

    same_rows = (
        True if expected is None
        else sorted(rows) == sorted(expected)
    )

    print("Rows returned:", len(rows))
    print("Identical results:", same_rows)
    print("All runs (ms):",
          [round(t, 3) for t in timings])
    print(f"Median time: {median:.3f} ms")

    results.append((label, median, same_rows))

    return rows


# Phase 1: Without index.
baseline = benchmark(
    "Original NOT EXISTS",
    original
)

benchmark(
    "Claude NOT IN - without index",
    not_in,
    baseline
)

benchmark(
    "Claude LEFT JOIN - without index",
    left_join,
    baseline
)

# Phase 2: With the shared recommended index.
start = time.perf_counter()

conn.execute(index_sql)
conn.commit()

index_time = (time.perf_counter() - start) * 1000

print(f"\nIndex creation time: {index_time:.3f} ms")

benchmark(
    "ChatGPT and Claude NOT EXISTS - with index",
    chatgpt_optimized,
    baseline
)

benchmark(
    "Claude NOT IN - with index",
    not_in,
    baseline
)

benchmark(
    "Claude LEFT JOIN - with index",
    left_join,
    baseline
)

# Final comparison.
baseline_time = results[0][1]

print("\n" + "=" * 75)
print("FINAL CONTROLLED COMPARISON")
print("=" * 75)

for label, median, same_rows in results:

    speedup = baseline_time / median

    reduction = (
        (baseline_time - median)
        / baseline_time * 100
    )

    print(
        f"{label}\n"
        f"  Median: {median:.3f} ms\n"
        f"  Speedup: {speedup:.2f}x\n"
        f"  Reduction: {reduction:.2f}%\n"
        f"  Identical results: {same_rows}"
    )

fastest = min(results, key=lambda r: r[1])

print("\nFastest version:", fastest[0])
print(f"Fastest median: {fastest[1]:.3f} ms")

print(
    "All versions returned identical results:",
    all(r[2] for r in results)
)

conn.close()

print("\nOriginal common database remains unchanged.")