import sqlite3
import time
import statistics
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
root = folder.parent.parent

# Open the common database in read-only mode.
db_path = root / "shop.db"
source = sqlite3.connect(
    db_path.as_uri() + "?mode=ro",
    uri=True
)

# Create a temporary in-memory copy for safe testing.
conn = sqlite3.connect(":memory:")
source.backup(conn)
source.close()

# Original common Q6 query.
original = """
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
ORDER BY c.customer_id;
"""

# Load the original ChatGPT optimization response.
statements = [
    q.strip()
    for q in (
        folder / "queries_optimized_chatgpt.sql"
    ).read_text(encoding="utf-8").split(";")
    if q.strip()
]

optimized = statements[0]
index_sql = statements[1]

# Confirm that no additional indexes exist.
extra_indexes = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'index'
      AND sql IS NOT NULL
""").fetchall()

print("OPTIMIZATION PERFORMANCE COMPARISON")
print("Python version:", sys.version.split()[0])
print("SQLite version:", sqlite3.sqlite_version)
print("Additional indexes before testing:", extra_indexes)
print("Method: 5 runs, first discarded, median of 4")

if extra_indexes:
    raise RuntimeError(
        "Unexpected indexes found in baseline database."
    )


def benchmark(label, query, expected=None):

    print("\n" + "=" * 60)
    print(label)
    print("=" * 60)

    print("EXPLAIN QUERY PLAN:")

    for row in conn.execute("EXPLAIN QUERY PLAN " + query):
        print(row)

    timings = []

    for run in range(5):
        start = time.perf_counter()
        rows = conn.execute(query).fetchall()
        elapsed = (time.perf_counter() - start) * 1000
        timings.append(elapsed)

    median_time = statistics.median(timings[1:])

    same_rows = (
        True if expected is None
        else sorted(rows) == sorted(expected)
    )

    print("Rows returned:", len(rows))
    print("Identical to original:", same_rows)
    print("All runs (ms):",
          [round(t, 3) for t in timings])
    print(f"Median time: {median_time:.3f} ms")

    return rows, median_time


# Test 1: Original query without index.
baseline_rows, baseline_time = benchmark(
    "Original query - without index",
    original
)

# Test 2: AI-optimized query without index.
optimized_rows, optimized_time = benchmark(
    "Optimized query - without index",
    optimized,
    baseline_rows
)

# Create the recommended index in the temporary database.
start = time.perf_counter()
conn.execute(index_sql)
conn.commit()
index_time = (time.perf_counter() - start) * 1000

print(f"\nIndex creation time: {index_time:.3f} ms")

# Test 3: AI-optimized query with index.
indexed_rows, indexed_time = benchmark(
    "Optimized query - with index",
    optimized,
    baseline_rows
)

# Final comparison.
print("\n" + "=" * 60)
print("FINAL PERFORMANCE SUMMARY")
print("=" * 60)

print(f"Original: {baseline_time:.3f} ms")
print(f"Optimized without index: {optimized_time:.3f} ms")
print(f"Optimized with index: {indexed_time:.3f} ms")

speedup = baseline_time / indexed_time
reduction = (
    (baseline_time - indexed_time)
    / baseline_time * 100
)

print(f"Speedup: {speedup:.2f}x")
print(f"Execution time reduction: {reduction:.2f}%")

print(
    "All results identical:",
    sorted(baseline_rows)
    == sorted(optimized_rows)
    == sorted(indexed_rows)
)

conn.close()

print("\nTemporary database closed.")
print("Original common database remains unchanged.")