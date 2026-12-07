-- Online shop schema (SQLite), close to third normal form (city and country are stored together).
-- Only indexes implied by PRIMARY KEY and UNIQUE are present (no extra indexes).

PRAGMA foreign_keys = ON;

CREATE TABLE customers (
    customer_id   INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    phone         TEXT,                         -- optional, may be NULL
    city          TEXT NOT NULL,
    country       TEXT NOT NULL,
    signup_date   TEXT NOT NULL CHECK (signup_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]')
);

CREATE TABLE products (
    product_id    INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT NOT NULL,
    price         REAL NOT NULL CHECK (price > 0),
    stock         INTEGER NOT NULL CHECK (stock >= 0)
);

CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date    TEXT NOT NULL CHECK (order_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    status        TEXT NOT NULL CHECK (status IN ('pending', 'shipped', 'delivered', 'cancelled')),
    shipped_date  TEXT,                         -- NULL while pending or cancelled (about 1% of delivered orders are also NULL on purpose)
    total_amount  REAL NOT NULL CHECK (total_amount >= 0)   -- sum of quantity * unit_price of its items
);

CREATE TABLE order_items (
    order_id      INTEGER NOT NULL REFERENCES orders(order_id),
    product_id    INTEGER NOT NULL REFERENCES products(product_id),
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    REAL NOT NULL CHECK (unit_price > 0),     -- price paid at purchase time
    PRIMARY KEY (order_id, product_id)
);
