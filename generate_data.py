"""Create shop.db from schema.sql and fill it with reproducible synthetic data.

Standard library only (sqlite3, random, datetime). random.seed(42).
"""
import os
import random
import sqlite3
import time
from datetime import date, timedelta

DB_FILE = "shop.db"
SCHEMA_FILE = "schema.sql"

N_CUSTOMERS = 5_000
N_PRODUCTS = 500
N_ORDERS = 200_000
START = date(2022, 1, 1)
END = date(2026, 10, 31)
SPAN_DAYS = (END - START).days

# Items per order: 1..6, weights chosen so the average is about 3 (about 600,000 items).
ITEM_COUNTS = [1, 2, 3, 4, 5, 6]
ITEM_WEIGHTS = [0.22, 0.22, 0.20, 0.16, 0.12, 0.08]

FIRST = ["Ana", "Bruno", "Carla", "Daniel", "Elena", "Felipe", "Grace", "Hugo", "Iris", "Jon",
         "Kira", "Liam", "Maya", "Noah", "Olivia", "Pedro", "Quinn", "Rosa", "Sam", "Tara"]
LAST = ["Silva", "Santos", "Smith", "Johnson", "Brown", "Lee", "Garcia", "Martin", "Costa",
        "Nguyen", "Khan", "Lopez", "Wilson", "Davis", "Moore", "Clark", "Young", "King"]
# (city, country) pairs
PLACES = [("Toronto", "Canada"), ("Vancouver", "Canada"), ("Montreal", "Canada"),
          ("New York", "USA"), ("Austin", "USA"), ("Seattle", "USA"),
          ("Sao Paulo", "Brazil"), ("Rio de Janeiro", "Brazil"), ("Curitiba", "Brazil"),
          ("London", "UK"), ("Manchester", "UK"), ("Berlin", "Germany"),
          ("Munich", "Germany"), ("Lisbon", "Portugal"), ("Porto", "Portugal")]
CATEGORIES = ["Electronics", "Books", "Home", "Clothing", "Sports", "Toys", "Beauty", "Garden"]


def iso(d):
    return d.isoformat()


def main():
    t0 = time.perf_counter()
    random.seed(42)

    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    con = sqlite3.connect(DB_FILE)
    con.execute("PRAGMA foreign_keys = ON")
    with open(SCHEMA_FILE, encoding="utf-8") as f:
        con.executescript(f.read())
    con.execute("PRAGMA foreign_keys = ON")  # executescript may reset per-connection state

    # ---- customers -------------------------------------------------------
    customers = []
    signup = {}
    for cid in range(1, N_CUSTOMERS + 1):
        city, country = random.choice(PLACES)
        first, last = random.choice(FIRST), random.choice(LAST)
        # signups are spread over the first 4 years so most customers can order for a long time
        sdate = START + timedelta(days=random.randint(0, 1500))
        signup[cid] = sdate
        phone = None if random.random() < 0.30 else "+1-555-%07d" % random.randint(0, 9_999_999)
        customers.append((cid, first, last, "user%d@example.com" % cid, phone, city, country, iso(sdate)))
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?,?)", customers)

    # ---- products --------------------------------------------------------
    products = []
    price = {}
    for pid in range(1, N_PRODUCTS + 1):
        cat = CATEGORIES[(pid - 1) % len(CATEGORIES)]
        p = round(random.uniform(3, 400), 2)
        price[pid] = p
        products.append((pid, "%s item %d" % (cat, pid), cat, p, random.randint(0, 500)))
    con.executemany("INSERT INTO products VALUES (?,?,?,?,?)", products)

    # ---- who orders ------------------------------------------------------
    all_ids = list(range(1, N_CUSTOMERS + 1))
    random.shuffle(all_ids)
    never = set(all_ids[: int(N_CUSTOMERS * 0.05)])          # 5% never order
    active = [c for c in all_ids if c not in never]
    heavy = active[: N_CUSTOMERS // 10]                      # 10% of all customers order half
    light = active[N_CUSTOMERS // 10:]

    # ---- orders and items ------------------------------------------------
    hot = list(range(1, 21))                                 # 20 popular products
    cold = list(range(21, N_PRODUCTS + 1))
    recent_cut = END - timedelta(days=30)

    orders_rows, item_rows = [], []
    for oid in range(1, N_ORDERS + 1):
        cid = random.choice(heavy) if random.random() < 0.5 else random.choice(light)
        first_day = max(signup[cid], START)
        odate = first_day + timedelta(days=random.randint(0, (END - first_day).days))

        n_items = random.choices(ITEM_COUNTS, ITEM_WEIGHTS)[0]
        chosen = set()
        while len(chosen) < n_items:
            pid = random.choice(hot) if random.random() < 0.30 else random.choice(cold)
            chosen.add(pid)
        total = 0.0
        for pid in sorted(chosen):
            qty = random.randint(1, 4)
            up = price[pid]
            total += qty * up
            item_rows.append((oid, pid, qty, up))

        if random.random() < 0.02:
            status, shipped = "cancelled", None
        elif odate > recent_cut:
            status = random.choice(["pending", "shipped"])
            shipped = iso(odate + timedelta(days=random.randint(1, 3))) if status == "shipped" else None
        else:
            status = "delivered"
            shipped = iso(odate + timedelta(days=random.randint(1, 5))) if random.random() > 0.01 else None
        orders_rows.append((oid, cid, iso(odate), status, shipped, round(total, 2)))

    with con:
        con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?)", orders_rows)
        con.executemany("INSERT INTO order_items VALUES (?,?,?,?)", item_rows)

    for table in ("customers", "products", "orders", "order_items"):
        n = con.execute("SELECT COUNT(*) FROM %s" % table).fetchone()[0]
        print("%-12s %9d rows" % (table, n))
    print("done in %.1f s" % (time.perf_counter() - t0))
    con.close()


if __name__ == "__main__":
    main()
