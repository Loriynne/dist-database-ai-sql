import sqlite3
import random
import datetime
import os


# Configuration
DB_FILE = "shop.db"
NUM_CUSTOMERS = 5000
NUM_PRODUCTS = 500
NUM_ORDERS = 200000
BATCH_SIZE = 5000

random.seed(42)


# Delete the existing database
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)


# Create database connection
conn = sqlite3.connect(DB_FILE)
conn.execute("PRAGMA foreign_keys = ON;")


# Create tables
conn.executescript("""
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    address TEXT
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    description TEXT,
    unit_price INTEGER NOT NULL CHECK (unit_price >= 0),
    stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0)
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    order_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'Pending'
        CHECK (status IN ('Pending', 'Processing', 'Shipped',
                         'Delivered', 'Cancelled')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price INTEGER NOT NULL CHECK (unit_price >= 0),
    UNIQUE (order_id, product_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")


# --------------------------------------------------
# 1. Generate customers
# --------------------------------------------------

first_names = [
    "James", "Emma", "Liam", "Olivia", "Noah",
    "Sophia", "Lucas", "Amelia", "Ethan", "Mia",
    "Daniel", "Charlotte", "Aiden", "Isabella",
    "Ryan", "Emily", "Alexander", "Grace"
]

last_names = [
    "Smith", "Brown", "Wilson", "Taylor", "Lee",
    "Martin", "Clark", "Walker", "Hall", "Young",
    "King", "Wright", "Scott", "Green", "Patel"
]

streets = [
    "Main Street", "Park Avenue", "Oak Street",
    "Maple Avenue", "King Street", "Lake Road"
]

customers = []

for customer_id in range(1, NUM_CUSTOMERS + 1):
    first_name = random.choice(first_names)
    last_name = random.choice(last_names)

    email = (
        f"{first_name.lower()}.{last_name.lower()}"
        f"{customer_id}@example.com"
    )

    phone = (
        f"604555{random.randint(1000, 9999)}"
        if random.random() < 0.85 else None
    )

    address = (
        f"{random.randint(1, 9999)} {random.choice(streets)}"
        if random.random() < 0.90 else None
    )

    customers.append((
        customer_id, first_name, last_name,
        email, phone, address
    ))

with conn:
    conn.executemany("""
        INSERT INTO customers (
            customer_id, first_name, last_name,
            email, phone, address
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, customers)


# --------------------------------------------------
# 2. Generate products
# --------------------------------------------------

categories = [
    ("Laptop", 50000, 200000),
    ("Headphones", 2000, 30000),
    ("Keyboard", 1500, 15000),
    ("Mouse", 1000, 10000),
    ("Monitor", 10000, 80000),
    ("Backpack", 2000, 12000),
    ("Notebook", 300, 2000),
    ("Water Bottle", 500, 4000),
    ("Phone Case", 500, 5000),
    ("USB Cable", 300, 3000)
]

products = []
product_prices = {}

for product_id in range(1, NUM_PRODUCTS + 1):
    category, min_price, max_price = random.choice(categories)

    product_name = f"{category} Model {product_id}"

    description = (
        f"High-quality {category.lower()} for everyday use."
        if random.random() < 0.85 else None
    )

    unit_price = random.randint(min_price, max_price)
    stock_quantity = random.randint(0, 1000)

    product_prices[product_id] = unit_price

    products.append((
        product_id, product_name, description,
        unit_price, stock_quantity
    ))

with conn:
    conn.executemany("""
        INSERT INTO products (
            product_id, product_name, description,
            unit_price, stock_quantity
        )
        VALUES (?, ?, ?, ?, ?)
    """, products)


# --------------------------------------------------
# 3. Configure customer order distribution
# --------------------------------------------------

customer_ids = list(range(1, NUM_CUSTOMERS + 1))
random.shuffle(customer_ids)

# 5% of customers never place an order
inactive_customers = customer_ids[:250]

# 10% of all customers place half of all orders
frequent_customers = customer_ids[250:750]

# Remaining active customers
regular_customers = customer_ids[750:]

# Guarantee every active customer has at least one order
frequent_orders = frequent_customers + random.choices(
    frequent_customers,
    k=100000 - len(frequent_customers)
)

regular_orders = regular_customers + random.choices(
    regular_customers,
    k=100000 - len(regular_customers)
)

order_customers = frequent_orders + regular_orders
random.shuffle(order_customers)


# --------------------------------------------------
# 4. Configure product popularity
# --------------------------------------------------

product_ids = list(range(1, NUM_PRODUCTS + 1))
random.shuffle(product_ids)

# 20 popular products account for approximately 30%
# of all order-item rows
popular_products = product_ids[:20]
regular_products = product_ids[20:]


# --------------------------------------------------
# 5. Configure dates and order statuses
# --------------------------------------------------

start_date = datetime.date(2022, 1, 1)
end_date = datetime.date(2026, 10, 31)

date_range = (end_date - start_date).days

# Precompute dates for faster generation
available_dates = [
    (start_date + datetime.timedelta(days=i)).isoformat()
    for i in range(date_range + 1)
]

statuses = [
    "Pending",
    "Processing",
    "Shipped",
    "Delivered",
    "Cancelled"
]

status_weights = [3, 5, 10, 80, 2]

# Generate 1 to 6 items per order.
# Weighted average: 3 items per order.
item_counts = [1, 2, 3, 4, 5, 6]
item_weights = [15, 25, 25, 20, 10, 5]


# --------------------------------------------------
# 6. Generate orders and order items in batches
# --------------------------------------------------

order_batch = []
item_batch = []
order_item_id = 1

for order_id in range(1, NUM_ORDERS + 1):

    customer_id = order_customers[order_id - 1]
    order_date = random.choice(available_dates)

    status = random.choices(
        statuses, weights=status_weights, k=1
    )[0]

    order_batch.append((
        order_id, customer_id, order_date, status
    ))

    num_items = random.choices(
        item_counts, weights=item_weights, k=1
    )[0]

    # Each item has a 30% probability of belonging
    # to the popular product group.
    num_popular = sum(
        random.random() < 0.30
        for _ in range(num_items)
    )

    num_regular = num_items - num_popular

    # Sampling without replacement prevents duplicate
    # products within the same order.
    selected_products = (
        random.sample(popular_products, num_popular)
        + random.sample(regular_products, num_regular)
    )

    for product_id in selected_products:

        quantity = random.choices(
            [1, 2, 3, 4, 5],
            weights=[70, 15, 8, 5, 2],
            k=1
        )[0]

        unit_price = product_prices[product_id]

        item_batch.append((
            order_item_id,
            order_id,
            product_id,
            quantity,
            unit_price
        ))

        order_item_id += 1

    # Insert each batch inside a transaction
    if len(order_batch) >= BATCH_SIZE or order_id == NUM_ORDERS:

        with conn:
            conn.executemany("""
                INSERT INTO orders (
                    order_id, customer_id, order_date, status
                )
                VALUES (?, ?, ?, ?)
            """, order_batch)

            conn.executemany("""
                INSERT INTO order_items (
                    order_item_id, order_id, product_id,
                    quantity, unit_price
                )
                VALUES (?, ?, ?, ?, ?)
            """, item_batch)

        order_batch.clear()
        item_batch.clear()


# --------------------------------------------------
# 7. Print final row counts
# --------------------------------------------------

tables = [
    "customers",
    "products",
    "orders",
    "order_items"
]

print("Database created successfully.")
print("\nTable row counts:")

for table in tables:
    count = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count:,}")

conn.close()