# Prompt C: six SQL queries (Claude, clean run)

- **Tool / model:** Claude Sonnet 5.5, same agent conversation (see `README.md`)
- **Date:** 2026-12-04
- **Time spent:** about 5 min of Loriynne's total of about 30 min for the rerun and check on 2026-12-05 (`test_queries.py`; split across files A to D by her estimate). Reading the queries is not included.

## Prompt (exact text, preceded in the real message by the extra line described in README.md)

```
Here is the final schema:
[the schema of this run, pasted from schema.sql]
Write one SQLite query for each question. Return the SQL for each question with one line explaining it, and nothing else.
1. (join) List the ten most recent orders with the customer name and city.
2. (aggregation) For each country, how many orders and what total revenue in 2025?
3. (subquery) Which customers spent more than the average customer in 2025?
4. (top-N) What are the 10 best-selling products by quantity, with their category?
5. (date filter) How many orders were placed in each month of 2025, excluding cancelled orders?
6. (anti-join) Which customers have never placed an order?
```

## Output

File: `../../clean_run/queries.sql` (SQL exactly as returned; the one-line explanations are the comments).

## Follow-ups

None were sent.

## How the queries were tested (`test_queries.py`, output in `output_tests.txt`)

1. A tiny hand-made database (4 customers, 3 products, 5 orders) whose right answers were worked out by hand first, including edge cases: an order at 23:30 on 2025-12-31 (inside 2025), one at 00:30 on 2026-01-01 (outside), a cancelled order, and a customer with no orders.
2. The full database (200,000 orders), comparing each query with an independent plain-Python calculation of the same question.

**Result: 6 of 6 passed on the tiny database and 7 of 7 comparisons passed on the full database, with no edits.** Loriynne reran the same tests on her computer on 2026-12-05 with the same result, `ALL PASS` (`output_tests_loriynne.txt`).

## Timing of each query (median of 4 runs after discarding the first; Claude workspace)

| Query | Median | Plan, short |
| --- | --- | --- |
| Q1 join | 176 ms | scan `orders`, primary-key lookups, temp B-tree for ORDER BY |
| Q2 aggregation | 136 ms | scan `order_items`, lookups, temp B-trees |
| Q3 subquery | 123 ms | CTE materialized, scalar subquery |
| **Q4 top-N** | **611 ms** | scan `order_items`, 3 lookups per row, temp B-trees (slowest) |
| Q5 date filter | 35 ms | scan `orders`, temp B-tree for GROUP BY |
| Q6 anti-join | 181 ms | SQLite built an automatic covering index and a Bloom filter |

Note: the plan lines in `output_timing_all_queries.txt` appear to come from an earlier version of `timing.py` that also printed `EXPLAIN QUERY PLAN`; the saved `timing.py` prints only the medians.

## Where the answers made a choice for us

The questions are ambiguous and the AI chose an interpretation, stating it in its one line. We tested what it wrote, not whether it is what a business wants:

- **Q1 and Q2:** "city" and "country" come from the order's shipping address, not from a customer field.
- **Q2 and Q3:** cancelled orders were excluded, although the question did not say so (Q5 did).
- **Q3:** "the average customer" was read as the average spend among customers who bought in 2025, not among all 5,000 customers. This changes the result: 776 customers are above the average of buyers, 1,184 would be above the average over all 5,000 customers (reproduced with `clean_run/q3_variants.py`, output in `clean_run/output_q3_variants.txt`).
- **Q3:** including cancelled orders would give 779 instead of 776 (same script).
- **Q4:** cancelled orders were excluded here too.
- **Q5:** months with no orders do not appear (all 12 months have orders in this data, checked).
- **Dates:** the answers used `>= '2025-01-01' AND < '2026-01-01'`, which is correct for text dates with a time part; `BETWEEN ... '2025-12-31'` would have lost the last day.

## What was wrong or weak

Nothing was wrong in result. The weak points are the interpretations above and Q4's cost (see Prompt D). Q3 has no tie-breaker in its ORDER BY, and the test compares customers as a set, so ties in the order are not detected.
