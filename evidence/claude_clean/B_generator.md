# Prompt B: data generator (Claude, clean run)

- **Tool / model:** Claude Sonnet 5.5, same agent conversation as Prompt A (see `README.md`)
- **Date:** 2026-12-04
- **Time spent:** about 8 min of Loriynne's total of about 30 min for the rerun and check on 2026-12-05 (`generate_data.py` and `checks.py`; split across files A to D by her estimate). Reading the code is not included.

## Prompt (exact text, preceded in the real message by the extra line described in README.md)

```
Write one Python 3 script that uses only the standard library (sqlite3, random, datetime).
It must create the file shop.db from the schema above (delete the file first if it exists), call random.seed(42), turn on PRAGMA foreign_keys, and insert data in batches with executemany inside transactions.
Sizes: 5,000 customers, 500 products, 200,000 orders, about 600,000 order items (1 to 6 per order).
Realism: about 10% of customers place about half of all orders; the 20 most popular products make about 30% of the items; about 2% of orders are cancelled; about 5% of customers never order; order dates run from 2022-01-01 to 2026-10-31; some optional columns contain NULL.
If the schema stores an order total, keep it consistent with the order items.
At the end print the row count of every table. It should run in under 3 minutes.
```

## Output

The script is `../../clean_run/generate_data.py`, saved exactly as returned, without any edit. It embeds the schema from Prompt A, builds customers (with 1 to 3 addresses each), categories, products, orders and order items, and prints row counts and a few sanity checks.

## Follow-ups

None were sent.

## Checks table (`checks.py`, output in `output_checks.txt`; run in the Claude workspace)

| Check | Result |
| --- | --- |
| Script runs without edits | Pass (4.4 s) |
| Row counts match the spec | customers 5,000; addresses 6,923; categories 10; products 500; orders 200,000; order items 607,754 |
| Foreign keys are valid | Pass (`PRAGMA foreign_key_check` returns 0 rows) |
| No impossible values (negative price, quantity <= 0) | Pass (0 rows) |
| Order dates inside 2022-01-01 to 2026-10-31 | Pass (0 outside) |
| No order before the customer's `created_at` | Pass (0 rows) |
| Shipping address belongs to the same customer | Pass (0 rows) |
| About 10% of customers place about half of the orders | 50.1% |
| Top 20 products make about 30% of the items | 28.9% |
| About 2% of orders cancelled | 2.01% |
| About 5% of customers never order | 5.00% |
| Some optional columns contain NULL | Pass (phone 1,522; state 858; description 104) |
| Totals consistent with items | Not applicable: this schema stores no order total |
| Same data on every run (seed 42) | Pass (Loriynne's rerun gave the same row counts, shares and SUM as the Claude workspace: `output_checks.txt` and `output_checks_loriynne.txt`) |

Items per order average 3.04 (the spec said 1 to 6).

Rerun on Loriynne's computer (2026-12-05): script ran unedited in 5.8 s and every row count, share and sum matched the Claude workspace exactly (`output_checks_loriynne.txt`).

## Limitations

- The checks were written and run by the planning session, not by the agent that wrote the script. They are independent of the script's own printed checks.
- The script is long (about 12 KB). Loriynne still has to read it and be able to explain how the skew (heavy customers, popular products) is produced.
