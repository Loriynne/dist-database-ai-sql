# Experiment A – AI-Assisted Database Schema Generation

## 1. Experiment Information

- AI Tool: ChatGPT
- Model: GPT-6.2 (self-reported in the original conversation; historical model version not independently verified)
- Date: December 4, 2026
- Database Engine: SQLite
- Objective: Generate a relational database schema for an online shop.

## 2. Original Prompt

You are helping me design a relational database in SQLite for an online shop.
Requirements:
- At least four related tables: customers, products, orders, order items.
- Primary keys, foreign keys, appropriate SQLite types, and NOT NULL and CHECK constraints where sensible.
- Third normal form. Do not add indexes other than those implied by PRIMARY KEY and UNIQUE.
Return the CREATE TABLE statements only, then a short list explaining each key and relationship.
No other text.

## 3. Original AI Response

```sql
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
```

## 4. Follow-up Prompts and Responses

No follow-up prompts were required to make the original
SQL schema executable.

## 5. Testing and Validation

The generated schema was executed using Python's sqlite3
module in an in-memory SQLite database.

| Validation Criterion | Result |
|---|---|
| SQL executes successfully | PASS |
| Four related tables | PASS |
| Primary key definitions | PASS |
| Foreign key definitions | PASS |
| Appropriate data types | PASS |
| NOT NULL constraint | PASS |
| CHECK constraint tests | PASS |
| Foreign key enforcement test | PASS |
| Third normal form | Checked by reading the design only (no automated test) |
| No unnecessary indexes | PASS |

### Schema Execution Output

```text
Tables created: [('customers',), ('products',), ('orders',), ('order_items',)]
```

### Primary and Foreign Key Verification

```text
Foreign key enforcement: 1
customers Primary key: ['customer_id'] Foreign keys: []
products Primary key: ['product_id'] Foreign keys: []
orders Primary key: ['order_id'] Foreign keys: [('customer_id', 'customers', 'customer_id')]
order_items Primary key: ['order_item_id'] Foreign keys: [('product_id', 'products', 'product_id'), ('order_id', 'orders', 'order_id')]
```

### Index Verification

```text
Indexes: [('sqlite_autoindex_customers_1', 'customers'), ('sqlite_autoindex_order_items_1', 'order_items')]
```

Both indexes were automatically created by SQLite to
enforce UNIQUE constraints.

### Constraint Enforcement Test Results

```text
PASS: NOT NULL constraint - NOT NULL constraint failed: customers.first_name
PASS: Negative product price - CHECK constraint failed: unit_price >= 0
PASS: Negative stock quantity - CHECK constraint failed: stock_quantity >= 0
PASS: Invalid customer foreign key - FOREIGN KEY constraint failed
PASS: Invalid order status - CHECK constraint failed: status IN ('Pending', 'Processing', 'Shipped',
                         'Delivered', 'Cancelled')
PASS: Invalid order item quantity - CHECK constraint failed: quantity > 0
```

All six executed constraint tests passed.

### Normalization Review

The schema separates customer, product, order and order
item information into individual tables. Non-key attributes
depend on their respective candidate keys, with no apparent
partial or transitive dependencies under the assumed
business rules.

The unit_price in order_items can represent the historical
selling price, independently of the current product price.

## 6. Errors and Limitations

No SQL execution errors were identified.

However, the following limitations were identified:

- The customers table does not contain separate city and
  country columns.
- The products table does not contain a category column.
- Monetary values are stored as INTEGER, but the monetary
  unit is not explicitly specified.
- The order_date column does not enforce a valid date format.

The missing city, country and category columns limit the
ability to answer some of the planned common database
questions. However, these columns were not explicitly
requested in the original prompt.

## 7. Corrections and Justifications

No corrections were required for successful execution.

For the common project database, separate city, country
and category columns should be considered. Monetary values
should also have a clearly defined unit.

The original schema was preserved without modifications
to maintain the integrity of the AI experiment.

## 8. Overall Evaluation

ChatGPT successfully generated a functional relational
database schema that satisfied the main structural
requirements of the prompt. All four tables were created
successfully, and all six executed constraint tests passed.

The schema demonstrates appropriate relational design,
referential integrity and data validation. However, some
attributes required for later analytical queries were
missing. This highlights the importance of providing
detailed requirements and reviewing AI-generated database
designs before implementation.

## 9. Time Spent

The exact experiment duration was not recorded.
