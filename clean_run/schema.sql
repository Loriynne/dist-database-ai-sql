PRAGMA foreign_keys = ON;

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
