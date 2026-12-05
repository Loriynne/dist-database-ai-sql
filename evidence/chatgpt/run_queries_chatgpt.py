import sqlite3
from pathlib import Path
import time

folder = Path(__file__).resolve().parent
db_path = folder.parent.parent / "shop.db"
sql_path = folder / "queries_original_chatgpt.sql"

conn = sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)
conn.execute("PRAGMA foreign_keys = ON")

queries = [
    q.strip()
    for q in sql_path.read_text(encoding="utf-8").split(";")
    if q.strip()
]

for i, query in enumerate(queries, start=1):
    print("\n" + "=" * 60)
    print(f"Q{i}")
    print("=" * 60)

    try:
        start = time.perf_counter()

        cursor = conn.execute(query)
        rows = cursor.fetchall()

        elapsed = (time.perf_counter() - start) * 1000

        print("Execution: PASS")
        print("Columns:", [d[0] for d in cursor.description])
        print("Rows returned:", len(rows))
        print(f"Execution time: {elapsed:.2f} ms")

        print("First 5 rows:")
        for row in rows[:5]:
            print(row)

    except sqlite3.Error as e:
        print("Execution: FAIL")
        print("Error:", e)

conn.close()