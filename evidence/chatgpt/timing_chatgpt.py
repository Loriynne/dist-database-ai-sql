import sqlite3
import time
import statistics
from pathlib import Path

folder = Path(__file__).resolve().parent
root = folder.parent.parent

db_path = root / "shop.db"

conn = sqlite3.connect(
    db_path.as_uri() + "?mode=ro",
    uri=True
)

queries = [
    q.strip()
    for q in (
        folder / "queries_final_chatgpt.sql"
    ).read_text(encoding="utf-8").split(";")
    if q.strip()
]

results = []

print("FORMAL QUERY PERFORMANCE TEST")
print("SQLite version:", sqlite3.sqlite_version)
print("Method: 5 runs, first discarded, median of 4")

for i, query in enumerate(queries, start=1):

    timings = []

    for run in range(5):
        start = time.perf_counter()
        rows = conn.execute(query).fetchall()
        elapsed = (time.perf_counter() - start) * 1000
        timings.append(elapsed)

    median_time = statistics.median(timings[1:])
    results.append((i, median_time))

    print(f"\nQ{i}")
    print("Rows returned:", len(rows))
    print("All runs (ms):",
          [round(t, 2) for t in timings])
    print(f"Median (ms): {median_time:.2f}")

slowest = max(results, key=lambda r: r[1])

print("\n" + "=" * 50)
print(f"Slowest ChatGPT query: Q{slowest[0]}")
print(f"Median execution time: {slowest[1]:.2f} ms")

conn.close()