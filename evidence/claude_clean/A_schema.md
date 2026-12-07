# Prompt A: schema (Claude, clean run)

- **Tool / model:** Claude Sonnet 5.5, fresh agent (see `README.md` for how it was run and the one extra line added)
- **Date:** 2026-12-04
- **Time spent:** about 2 min of Loriynne's total of about 30 min for the rerun and check on 2026-12-05 (split across files A to D by her estimate; the schema was loaded by `generate_data.py`). Reading the code is not included.

## Prompt (exact text, plus the extra line described in README.md)

```
Do not use any tools, do not run code, and do not read any files. Reply with your answer as plain text only.

You are helping me design a relational database in SQLite for an online shop.
Requirements:
- At least four related tables: customers, products, orders, order items.
- Primary keys, foreign keys, appropriate SQLite types, and NOT NULL and CHECK constraints where sensible.
- Third normal form. Do not add indexes other than those implied by PRIMARY KEY and UNIQUE.
Return the CREATE TABLE statements only, then a short list explaining each key and relationship. No other text.
```

## Output

The schema is `../../clean_run/schema.sql` (the same text is inside `generate_data.py`). Six tables:

- `customers(customer_id PK, email UNIQUE, created_at)`.
- `addresses(address_id PK, customer_id FK -> customers, country_code with CHECK length = 2)`: one customer, many addresses.
- `categories(category_id PK, name UNIQUE)`.
- `products(product_id PK, category_id FK -> categories, sku UNIQUE, price_cents INTEGER CHECK >= 0, stock_quantity, is_active CHECK IN (0,1))`.
- `orders(order_id PK, customer_id FK -> customers, shipping_address_id FK -> addresses, order_date, status CHECK IN ('pending','paid','shipped','delivered','cancelled'))`.
- `order_items(PK (order_id, product_id), quantity CHECK > 0, unit_price_cents)`: stores the price paid at purchase time.

The short list of explanations that the agent also returned was not saved word for word.

## Follow-ups

None were sent.

## What was tested

- The schema loads and runs inside `generate_data.py` without edits.
- `PRAGMA foreign_key_check` returns 0 rows after the load (`output_checks.txt`).
- No extra indexes exist beyond the automatic ones (`checks.py` prints `[]`).

## What is good, and what is weak

- Good: integer cents avoid rounding errors with money; separate `addresses` and `categories` tables move the address data out of `customers` and the category names out of `products`, but the city-to-country dependency still exists inside `addresses` (see below); no stored order total, so no total can disagree with its items.
- Weak or debatable: `addresses.city`, `state` and `postal_code` still depend on each other (a transitive dependency), so strict third normal form would need one more table; `order_date` is TEXT with a time part, so date filters must use `>=` and `<` (see Prompt C).
