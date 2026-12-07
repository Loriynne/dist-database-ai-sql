# Prompt B: data generator (Claude)

- **Tool / model:** Claude (claude.ai), Claude Sonnet 5.5, same conversation as Prompt A
- **Date:** 2026-12-01
- **Time spent:** about 8 min

## Prompt (exact text from the master plan)

```
Write one Python 3 script that uses only the standard library (sqlite3, random, datetime).
It must create the file shop.db from the schema above (delete the file first if it exists), call random.seed(42), turn on PRAGMA foreign_keys, and insert data in batches with executemany inside transactions.
Sizes: 5,000 customers, 500 products, 200,000 orders, about 600,000 order items (1 to 6 per order).
Realism: about 10% of customers place about half of all orders; the 20 most popular products make about 30% of the items; about 2% of orders are cancelled; about 5% of customers never order; order dates run from 2022-01-01 to 2026-10-31; some optional columns contain NULL.
If the schema stores an order total, keep it consistent with the order items.
At the end print the row count of every table. It should run in under 3 minutes.
```

## Output

The script is `generate_data.py`. It reads `schema.sql`, which is the schema from Prompt A.

How it works, in order: creates the database; inserts customers and products; chooses the 5% of customers who never order, the 10% "heavy" customers and the other customers; for each order picks a customer (50% from the heavy group), a date between the customer's signup date and 2026-10-31, 1 to 6 distinct products (30% of picks from the 20 popular products), a quantity of 1 to 4, a status, and the order total; inserts orders and items in bulk with `executemany`.

## Checks table (`checks.py`, output in `output_checks.txt`)

| Check | Result |
| --- | --- |
| Script runs without edits | Pass (3 s) |
| Row counts match the spec | 5,000 / 500 / 200,000 / 597,020 items |
| Foreign keys are valid | Pass (`PRAGMA foreign_key_check` returns no rows) |
| No impossible values | Pass (no negative price, quantity or total; dates inside 2022-01-01 to 2026-10-31; no order before the customer's signup) |
| Totals consistent | Pass (0 orders whose total differs from the sum of items; 0 orders without items) |
| Skew as requested | Top 10% of customers: 50.3% of orders. Top 20 products: 29.6% of items |
| Cancelled and no-order shares | 2.02% cancelled; 5.00% of customers with no orders |
| NULLs present | Pass (1,510 phone numbers, 9,600 shipped dates) |
| Reproducible | Pass for row counts and check results (same on Python 3.13.18 and 3.14.6); the comparison of two database dumps was not saved to an output file |
| Run time under 3 minutes | Pass (3 s) |
| We can explain every line | [Loriynne: read the script and mark any line you cannot explain] |

## Follow-ups

None were sent.

## What was wrong or weak

- Nothing failed a check, but one requirement of the prompt was not met: the script inserts orders and items with one `executemany` each, not in batches. About 1% of delivered orders (1,907 rows) have no `shipped_date` on purpose (random NULLs, see `generate_data.py`). One dead line (an unused variable) was left in the first draft and removed.
- The skew is built in on purpose: "heavy" customers are chosen at random and each of them orders about as often as the others in the heavy group, so the distribution has two levels, not a smooth long tail like real shops.
- Customers, names, emails and cities are made up from short lists, so many customers share the same name. Fine for query testing, not realistic.
- The seed makes the data reproducible. Python 3.13.18 and 3.14.6 gave the same row counts and check results. A different Python version could still change `random` results, so after Sammani builds her own database, compare the row counts and `SELECT SUM(total_amount) FROM orders` before comparing timings (see the README).

## What was changed by hand

Nothing was changed by hand in this run.
