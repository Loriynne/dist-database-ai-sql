# Prompt A: schema (Claude)

- **Tool / model:** Claude (claude.ai), Claude Sonnet 5.5
- **Date:** 2026-12-01
- **Time spent:** [Loriynne: fill in your own time reviewing and re-running]

## Prompt (exact text from the master plan)

```
You are helping me design a relational database in SQLite for an online shop.
Requirements:
- At least four related tables: customers, products, orders, order items.
- Primary keys, foreign keys, appropriate SQLite types, and NOT NULL and CHECK constraints where sensible.
- Third normal form. Do not add indexes other than those implied by PRIMARY KEY and UNIQUE.
Return the CREATE TABLE statements only, then a short list explaining each key and relationship. No other text.
```

## Output

The CREATE TABLE statements are in `schema.sql`. Keys and relationships:

- `customers(customer_id PK, email UNIQUE)`: one row per customer.
- `products(product_id PK)`: one row per product, with a category.
- `orders(order_id PK, customer_id FK -> customers)`: each order belongs to one customer (one customer, many orders).
- `order_items(PK (order_id, product_id), order_id FK -> orders, product_id FK -> products)`: resolves the many-to-many relation between orders and products. `unit_price` stores the price paid at purchase time, `quantity` how many.
- `orders.total_amount` is stored and must equal the sum of `quantity * unit_price` of its items (checked after Prompt B).

## Follow-ups

None were sent.

## What was tested

- The file runs (it is executed by `generate_data.py`).
- `PRAGMA foreign_key_check` returns no rows after data load.
- No extra indexes exist (`SELECT name FROM sqlite_master WHERE type='index'` shows only automatic ones).

## What is weak or debatable (use in Part C and Q&A)

- `customers.city` and `customers.country`: a city determines its country in practice, which is a transitive dependency, so strict 3NF would use a separate `cities` or `locations` table. I kept them together because a city name can repeat across countries and the project only needs four tables. State this honestly if asked about 3NF.
- `products.category` is plain text, not a separate `categories` table. Query 4 needs the category, so this keeps it a single join. Acceptable in 3NF (category depends on the product key), but not the only design.
- Money is stored as `REAL`. That is simple but floating point can drift in sums; cents as `INTEGER` is the safer design. We compare totals with a 0.005 tolerance.
- The `CHECK` on dates only checks the text pattern `YYYY-MM-DD`, not that the date is real.
- No index on `orders.customer_id`, even though it is a foreign key. That was required by the prompt, and it is exactly what makes Query 6 slow (see D_optimize.md).

## What was changed by hand

[Loriynne: nothing was changed in this run. If you change anything after reading it, write it here.]
