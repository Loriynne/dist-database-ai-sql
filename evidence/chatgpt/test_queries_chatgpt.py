import sqlite3
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
root = folder.parent.parent

conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(
    (root / "schema.sql").read_text(encoding="utf-8")
)

# Create a small dataset with known answers.

customers = [
    (1, "Alice", "Smith", "alice@test.com", None,
     "Vancouver", "Canada", "2022-01-01"),
    (2, "Bob", "Brown", "bob@test.com", None,
     "Toronto", "Canada", "2022-01-01"),
    (3, "Charlie", "Lee", "charlie@test.com", None,
     "London", "UK", "2022-01-01"),
    (4, "Diana", "King", "diana@test.com", None,
     "London", "UK", "2022-01-01")
]

products = [
    (1, "Laptop", "Electronics", 100.0, 50),
    (2, "Book", "Books", 20.0, 100),
    (3, "Mouse", "Electronics", 10.0, 100)
]

orders = [
    (1, 1, "2025-01-10", "delivered", "2025-01-11", 200.0),
    (2, 1, "2025-02-15", "delivered", "2025-02-16", 100.0),
    (3, 2, "2025-01-20", "delivered", "2025-01-21", 60.0),
    (4, 2, "2025-03-10", "cancelled", None, 500.0),
    (5, 3, "2025-02-20", "delivered", "2025-02-21", 40.0),
    (6, 3, "2024-12-15", "delivered", "2024-12-16", 100.0)
]

items = [
    (1, 1, 2, 100.0),
    (2, 1, 1, 100.0),
    (3, 2, 3, 20.0),
    (4, 1, 5, 100.0),
    (5, 3, 4, 10.0),
    (6, 1, 1, 100.0)
]

with conn:
    conn.executemany(
        "INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)",
        customers
    )
    conn.executemany(
        "INSERT INTO products VALUES (?,?,?,?,?)",
        products
    )
    conn.executemany(
        "INSERT INTO orders VALUES (?,?,?,?,?,?)",
        orders
    )
    conn.executemany(
        "INSERT INTO order_items VALUES (?,?,?,?)",
        items
    )

queries = [
    q.strip()
    for q in (
        folder / (sys.argv[1] if len(sys.argv) > 1 else "queries_original_chatgpt.sql")
    ).read_text(encoding="utf-8").split(";")
    if q.strip()
]

# Manually calculated expected answers.
# Q2 uses non-cancelled orders for both count and revenue.
# Q3 calculates average spending among active buyers.
# Q4 excludes cancelled orders.

expected = {
    1: [
        (4, "2025-03-10", "Bob", "Brown", "Toronto"),
        (5, "2025-02-20", "Charlie", "Lee", "London"),
        (2, "2025-02-15", "Alice", "Smith", "Vancouver"),
        (3, "2025-01-20", "Bob", "Brown", "Toronto"),
        (1, "2025-01-10", "Alice", "Smith", "Vancouver"),
        (6, "2024-12-15", "Charlie", "Lee", "London")
    ],
    2: [
        ("Canada", 3, 360.0),
        ("UK", 1, 40.0)
    ],
    3: [
        (1, "Alice", "Smith", 300.0)
    ],
    4: [
        (1, "Laptop", "Electronics", 4),
        (3, "Mouse", "Electronics", 4),
        (2, "Book", "Books", 3)
    ],
    5: [
        ("2025-01", 2),
        ("2025-02", 2)
    ],
    6: [
        (4, "Diana", "King", "diana@test.com")
    ]
}

passed = 0

for i, query in enumerate(queries, start=1):
    actual = conn.execute(query).fetchall()

    if i in (2, 6):
        success = sorted(actual) == sorted(expected[i])
    else:
        success = actual == expected[i]

    print(f"\nQ{i}: {'PASS' if success else 'FAIL'}")
    print("Expected:", expected[i])
    print("Actual:  ", actual)

    if success:
        passed += 1

print(f"\nTotal passed: {passed}/{len(queries)}")

conn.close()