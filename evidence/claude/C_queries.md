# Prompt C: SQL from questions (Claude)

- **Tool / model:** Claude (claude.ai), Claude Sonnet 5.5
- **Date:** 2026-12-01
- **Time spent:** about 5 min

## Prompt (exact text from the master plan, six starting questions)

```
Here is the final schema:
[paste schema.sql]
Write one SQLite query for each question. Return the SQL for each question with one line explaining it, and nothing else.
1. (join) List the ten most recent orders with the customer name and city.
2. (aggregation) For each country, how many orders and what total revenue in 2025?
3. (subquery) Which customers spent more than the average customer in 2025?
4. (top-N) What are the 10 best-selling products by quantity, with their category?
5. (date filter) How many orders were placed in each month of 2025, excluding cancelled orders?
6. (anti-join) Which customers have never placed an order?
```

## Output

First version: `queries_original.sql`. Final version after testing: `queries_final.sql` (differs in Q2, Q3 and Q4, see below).

| # | Kind | One-line explanation |
| --- | --- | --- |
| 1 | join | Join orders to customers, sort by date and id descending, take 10. |
| 2 | aggregation | Join orders to customers, filter 2025, group by country, count and sum `total_amount`. |
| 3 | subquery | Total spent per customer in 2025, compared with the average of those totals. |
| 4 | top-N | Sum `quantity` per product, join to products for the category, order descending, `LIMIT 10`. |
| 5 | date filter | Filter 2025 and status not cancelled, group by `strftime('%Y-%m', order_date)`. |
| 6 | anti-join | `NOT EXISTS` over orders for each customer. |

## How the queries were tested (`test_queries.py`)

1. **Tiny hand-made database** (4 customers, 3 products, 5 orders, with an order on 2025-12-31 and one on 2026-01-01, a cancelled order, and a customer with no orders). The right answers were worked out by hand before running the queries.
2. **Full database** against an independent calculation in plain Python (loops and dictionaries, no SQL).

Results: `output_tests_original.txt` and `output_tests_final.txt`. Both versions pass every test on both databases.

Limit: `test_queries.py` chooses the expected values for Q2, Q3 and Q4 by checking whether the query text excludes cancelled orders, so it checks that each version is consistent with its own reading, not that the reading is right.

## What was incorrect, incomplete or misleading

No query returned wrong rows for the reading it implements. What the tests showed:

1. **Q2 and Q3, first version: cancelled orders counted as revenue.** The question says "total revenue" and "spent" and does not mention cancelled orders, so the first version included them. A cancelled order produces no revenue, so that number is misleading. In the tiny database, Canada showed 4 orders and 120.00 instead of 3 orders and 60.00. Final version adds `AND status <> 'cancelled'`. This is a choice about what the question means; write it down as an assumption in the report.
2. **Q3, "the average customer".** This can mean the average over customers who bought in 2025 (what the query does) or over all 5,000 customers, including those who spent nothing, which gives a lower average and more customers above it. The question does not say. The query uses buyers only; state this.
3. **Q1 and Q4 are deterministic only because of the tie-breakers.** Without `o.order_id DESC` in Q1 and `p.product_id` in Q4, two rows with the same date or the same quantity could come back in a different order on another run. The tie-breakers are in the query.
4. **A mistake in our own hand-made test, not in the query.** The first expected answer for Q4 on the tiny database was wrong (we had counted units by hand incorrectly: Book 10+1 = 11, Pen 10). The query was right and the test expectation was wrong.
5. **Q4 counted cancelled orders as sales.** The first version summed units from cancelled orders too, which changes the top-10 on the full database. The final version excludes them, as Q2, Q3 and Q5 do.

## Timing of all six queries on the full database (`output_timing_all_queries.txt`)

Median of 4 runs after discarding the first. On the cloud workspace used for this run (Python 3.13.18, SQLite 3.53.1): Q1 about 49 ms, Q2 about 45 ms, Q3 about 99 ms, Q4 about 387 ms, Q5 about 45 ms, **Q6 about 3,458 ms (the slowest)**. Rerun on your machine; absolute times will differ.

Note: the Q4 time above was measured before Q4 was changed to exclude cancelled orders (see item 5). The other five queries did not change. Rerun `python timing.py queries_final.sql` to get the final Q4 time.

## Follow-ups

None were sent.

## What was changed by hand

Q2, Q3 and Q4 were changed after testing, as described above. No other changes.
