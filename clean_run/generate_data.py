#!/usr/bin/env python3
"""Create and populate shop.db (SQLite) with synthetic online-shop data.

Standard library only: sqlite3, random, datetime (plus os/time/itertools helpers).
"""
import os
import random
import sqlite3
import time
from datetime import date, timedelta
from itertools import accumulate

DB_PATH = "shop.db"

N_CUSTOMERS = 5_000
N_PRODUCTS = 500
N_ORDERS = 200_000
BATCH_SIZE = 50_000

START = date(2022, 1, 1)
END = date(2026, 10, 31)
SPAN = (END - START).days            # last valid day offset

SCHEMA = """
CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL CHECK (length(trim(first_name)) > 0),
    last_name     TEXT NOT NULL CHECK (length(trim(last_name)) > 0),
    email         TEXT NOT NULL UNIQUE CHECK (email LIKE '%_@_%._%'),
    phone         TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE addresses (
    address_id    INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL
                  REFERENCES customers (customer_id)
                  ON UPDATE CASCADE ON DELETE CASCADE,
    street        TEXT NOT NULL,
    city          TEXT NOT NULL,
    state         TEXT,
    postal_code   TEXT NOT NULL,
    country_code  TEXT NOT NULL CHECK (length(country_code) = 2)
);

CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE CHECK (length(trim(name)) > 0)
);

CREATE TABLE products (
    product_id     INTEGER PRIMARY KEY,
    category_id    INTEGER NOT NULL
                   REFERENCES categories (category_id)
                   ON UPDATE CASCADE ON DELETE RESTRICT,
    sku            TEXT NOT NULL UNIQUE,
    name           TEXT NOT NULL CHECK (length(trim(name)) > 0),
    description    TEXT,
    price_cents    INTEGER NOT NULL CHECK (price_cents >= 0),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    is_active      INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE orders (
    order_id            INTEGER PRIMARY KEY,
    customer_id         INTEGER NOT NULL
                        REFERENCES customers (customer_id)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
    shipping_address_id INTEGER NOT NULL
                        REFERENCES addresses (address_id)
                        ON UPDATE CASCADE ON DELETE RESTRICT,
    order_date          TEXT NOT NULL DEFAULT (datetime('now')),
    status              TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled'))
);

CREATE TABLE order_items (
    order_id           INTEGER NOT NULL
                       REFERENCES orders (order_id)
                       ON UPDATE CASCADE ON DELETE CASCADE,
    product_id         INTEGER NOT NULL
                       REFERENCES products (product_id)
                       ON UPDATE CASCADE ON DELETE RESTRICT,
    quantity           INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_cents   INTEGER NOT NULL CHECK (unit_price_cents >= 0),
    PRIMARY KEY (order_id, product_id)
);
"""

FIRST_NAMES = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
               "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
               "Thomas", "Sarah", "Daniel", "Karen", "Maria", "Carlos", "Ana", "Luis", "Wei",
               "Mei", "Raj", "Priya", "Ahmed", "Fatima", "Hans", "Greta", "Pierre", "Chloe"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Taylor",
              "Thomas", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White",
              "Harris", "Clark", "Lewis", "Walker", "Young", "Allen", "King", "Silva", "Chen",
              "Patel", "Kim", "Nguyen", "Muller", "Dubois"]
STREETS = ["Main", "Oak", "Maple", "Cedar", "Pine", "Elm", "Washington", "Lake", "Hill",
           "Sunset", "Park", "River", "Church", "Highland", "Mill"]
STREET_TYPES = ["St", "Ave", "Rd", "Blvd", "Ln"]
# (city, state/province or None, country_code); state is NULL outside US/CA.
PLACES = [("New York", "NY", "US"), ("Los Angeles", "CA", "US"), ("Chicago", "IL", "US"),
          ("Houston", "TX", "US"), ("Atlanta", "GA", "US"), ("Seattle", "WA", "US"),
          ("Denver", "CO", "US"), ("Boston", "MA", "US"), ("Toronto", "ON", "CA"),
          ("Vancouver", "BC", "CA"), ("London", None, "GB"), ("Berlin", None, "DE"),
          ("Sao Paulo", None, "BR"), ("Paris", None, "FR")]
PLACE_WEIGHTS = [10, 9, 8, 7, 6, 6, 5, 5, 4, 3, 3, 2, 2, 2]

CATEGORIES = ["Electronics", "Books", "Home & Kitchen", "Clothing", "Sports & Outdoors",
              "Toys & Games", "Beauty", "Garden", "Office Supplies", "Pet Supplies"]
ADJECTIVES = ["Classic", "Premium", "Compact", "Deluxe", "Eco", "Smart", "Portable", "Ultra",
              "Basic", "Pro", "Essential", "Vintage"]
NOUNS = ["Lamp", "Backpack", "Headphones", "Mug", "Notebook", "Bottle", "Chair", "Speaker",
         "Jacket", "Blender", "Puzzle", "Charger", "Keyboard", "Sneakers", "Tent", "Camera"]


def hms(seconds):
    return f"{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def insert_batches(conn, sql, rows, batch_size=BATCH_SIZE):
    """executemany in explicit transactions, one transaction per batch."""
    for i in range(0, len(rows), batch_size):
        conn.execute("BEGIN")
        try:
            conn.executemany(sql, rows[i:i + batch_size])
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise


def main():
    t0 = time.time()
    random.seed(42)

    for suffix in ("", "-journal", "-wal", "-shm"):
        if os.path.exists(DB_PATH + suffix):
            os.remove(DB_PATH + suffix)

    conn = sqlite3.connect(DB_PATH, isolation_level=None)  # manual BEGIN/COMMIT
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA synchronous = OFF")
    conn.execute("PRAGMA journal_mode = MEMORY")
    conn.executescript(SCHEMA)

    day_str = [(START + timedelta(days=i)).isoformat() for i in range(SPAN + 1)]

    # ---------------- customers ----------------
    customers, signup = [], {}
    for cid in range(1, N_CUSTOMERS + 1):
        fn, ln = random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
        email = f"{fn}.{ln}.{cid}@example.com".lower()
        phone = None if random.random() < 0.30 else \
            f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        offset = random.randint(0, SPAN - 30)      # signup leaves room for orders afterwards
        signup[cid] = offset
        created = f"{day_str[offset]} {hms(random.randrange(86400))}"
        customers.append((cid, fn, ln, email, phone, created))
    insert_batches(conn, "INSERT INTO customers VALUES (?,?,?,?,?,?)", customers)

    # ---------------- addresses (1-3 per customer) ----------------
    addresses, cust_addrs, aid = [], {}, 0
    for cid in range(1, N_CUSTOMERS + 1):
        n = random.choices([1, 2, 3], weights=[70, 22, 8])[0]
        ids = []
        for _ in range(n):
            aid += 1
            city, state, cc = random.choices(PLACES, weights=PLACE_WEIGHTS)[0]
            street = f"{random.randint(1, 9999)} {random.choice(STREETS)} {random.choice(STREET_TYPES)}"
            addresses.append((aid, cid, street, city, state, f"{random.randint(10000, 99999)}", cc))
            ids.append(aid)
        cust_addrs[cid] = ids
    insert_batches(conn, "INSERT INTO addresses VALUES (?,?,?,?,?,?,?)", addresses)

    # ---------------- categories & products ----------------
    insert_batches(conn, "INSERT INTO categories VALUES (?,?)",
                   [(i + 1, name) for i, name in enumerate(CATEGORIES)])

    popular = random.sample(range(1, N_PRODUCTS + 1), 20)
    popular_set = set(popular)
    others = [p for p in range(1, N_PRODUCTS + 1) if p not in popular_set]
    pop_cum = list(accumulate(1.0 / (i + 1) for i in range(20)))   # Zipf-like skew inside top 20

    products, price = [], {}
    for pid in range(1, N_PRODUCTS + 1):
        cents = int(random.lognormvariate(8.0, 0.9))
        cents = max(199, min(cents, 299_999)) // 100 * 100 + 99
        price[pid] = cents
        desc = None if random.random() < 0.20 else \
            f"{random.choice(ADJECTIVES)} {random.choice(NOUNS).lower()} for everyday use."
        stock = 0 if random.random() < 0.08 else random.randint(1, 500)
        active = 1 if (pid in popular_set or random.random() < 0.95) else 0
        products.append((pid, random.randint(1, len(CATEGORIES)), f"SKU-{pid:05d}",
                         f"{random.choice(ADJECTIVES)} {random.choice(NOUNS)}",
                         desc, cents, stock, active))
    insert_batches(conn, "INSERT INTO products VALUES (?,?,?,?,?,?,?,?)", products)

    # ---------------- orders ----------------
    ids = list(range(1, N_CUSTOMERS + 1))
    random.shuffle(ids)
    n_never = round(0.05 * N_CUSTOMERS)            # 5% never order
    orderers = ids[n_never:]
    n_heavy = round(0.10 * N_CUSTOMERS)            # 10% of all customers -> ~50% of orders
    heavy, light = orderers[:n_heavy], orderers[n_heavy:]

    raw = []
    for _ in range(N_ORDERS):
        cid = random.choice(heavy) if random.random() < 0.5 else random.choice(light)
        day = random.randint(min(signup[cid] + 1, SPAN), SPAN)
        raw.append((day, random.randrange(86400), cid, random.choice(cust_addrs[cid])))
    raw.sort()                                     # chronological order_id

    order_rows = []
    cancelled = heavy_orders = 0
    heavy_set = set(heavy)
    for oid, (day, secs, cid, addr) in enumerate(raw, start=1):
        if random.random() < 0.02:
            status = "cancelled"
            cancelled += 1
        elif SPAN - day > 14:
            status = "delivered"
        else:
            status = random.choices(["pending", "paid", "shipped", "delivered"],
                                    weights=[20, 30, 30, 20])[0]
        heavy_orders += cid in heavy_set
        order_rows.append((oid, cid, addr, f"{day_str[day]} {hms(secs)}", status))
    insert_batches(conn, "INSERT INTO orders VALUES (?,?,?,?,?)", order_rows)

    # ---------------- order items (1-6 per order, mean ~3.04) ----------------
    count_cum = list(accumulate([22, 22, 18, 16, 12, 10]))
    qty_cum = list(accumulate([70, 18, 7, 3, 2]))
    buf, n_items, n_popular_items = [], 0, 0
    sql_items = "INSERT INTO order_items VALUES (?,?,?,?)"

    for oid in range(1, N_ORDERS + 1):
        n = random.choices(range(1, 7), cum_weights=count_cum)[0]
        chosen = set()
        while len(chosen) < n:                      # distinct products per order (PK)
            if random.random() < 0.30:
                chosen.add(random.choices(popular, cum_weights=pop_cum)[0])
            else:
                chosen.add(random.choice(others))
        for pid in sorted(chosen):
            qty = random.choices(range(1, 6), cum_weights=qty_cum)[0]
            unit = price[pid] if random.random() < 0.80 else \
                int(price[pid] * random.uniform(0.85, 1.10))
            buf.append((oid, pid, qty, unit))
            n_popular_items += pid in popular_set
        n_items += len(chosen)
        if len(buf) >= BATCH_SIZE:
            insert_batches(conn, sql_items, buf)
            buf = []
    if buf:
        insert_batches(conn, sql_items, buf)

    # ---------------- report ----------------
    print("Row counts:")
    for table in ("customers", "addresses", "categories", "products", "orders", "order_items"):
        print(f"  {table:<12} {conn.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:>9,}")
    print("\nSanity checks:")
    print(f"  FK violations:            {len(conn.execute('PRAGMA foreign_key_check').fetchall())}")
    print(f"  Orders from top-10% custs: {heavy_orders / N_ORDERS:.1%}")
    print(f"  Items in top-20 products:  {n_popular_items / n_items:.1%}")
    print(f"  Cancelled orders:          {cancelled / N_ORDERS:.1%}")
    print(f"  Customers with no orders:  "
          f"{conn.execute('SELECT COUNT(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)').fetchone()[0] / N_CUSTOMERS:.1%}")
    print(f"\nDone in {time.time() - t0:.1f}s")
    conn.close()


if __name__ == "__main__":
    main()
