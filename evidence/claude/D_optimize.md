# Prompt D: optimization of the slowest query (Claude)

- **Tool / model:** Claude (claude.ai), Claude Sonnet 5.5
- **Date:** 2026-12-01
- **Time spent:** about 15 min

## Query chosen

Q6 (customers who never placed an order) was the slowest of the six on the full database. In the first timing run (Claude's test environment) its median was about 3.4 seconds; on Loriynne's notebook it is about 5.3 seconds.

## Prompt (exact text from the master plan)

```
Here is a query and the output of EXPLAIN QUERY PLAN for it:
[query]
[plan]
Suggest an optimized version. Keep the result identical. Explain what you changed and why, and list any index you recommend as a separate CREATE INDEX statement.
```

The `[query]` pasted was Q6 from `queries_final.sql`. The `[plan]` was:

```
SCAN c
CORRELATED SCALAR SUBQUERY 1
SCAN o
```

## Output

File: `queries_optimized.sql`.

**What the plan says.** The outer query scans all 5,000 customers. For each customer the correlated `NOT EXISTS` subquery scans the `orders` table (`SCAN o`) looking for an order of that customer. There is no index on `orders.customer_id`, so each search is a full scan. A customer who has orders is found early and the scan stops; each of the 250 customers who never ordered forces a full scan of 200,000 rows.

**Rewrites** (both return the same 250 rows):
- `NOT IN (SELECT customer_id FROM orders)`: the subquery no longer depends on the outer row, so SQLite computes it once and keeps the result. This is safe because `orders.customer_id` is `NOT NULL`; with a nullable column `NOT IN` would return no rows if any value were NULL.
- `LEFT JOIN orders ... WHERE o.order_id IS NULL`: keeps the customers without a matching order.

**Index (separate, not part of the schema):**

```sql
CREATE INDEX idx_orders_customer ON orders(customer_id);
```

It lets SQLite look up the orders of one customer directly instead of scanning the table. It also helps any other query that filters or joins on `orders.customer_id`, such as Q2 and Q3.

## Test (`compare.py`)

Every version returns the same 250 rows (compared as sorted lists). Median of 4 runs after discarding the first. Final timing machine: Python 3.14.6, SQLite 3.50.4, Loriynne's notebook. (A first run in Claude's test environment, Python 3.13.18 and SQLite 3.53.1, gave the same query plans and the same ranking of the versions, with different absolute times.) The raw output of the notebook run is not included in this folder; `output_compare_q6.txt` is the Claude workspace run.

| Version | Median | Query plan |
| --- | --- | --- |
| Original (`NOT EXISTS`) | 5,279.9 ms | scan customers; correlated subquery scans orders |
| Original + index | 3.8 ms | correlated subquery uses `idx_orders_customer` (covering index) |
| Rewrite `NOT IN` | 53.1 ms | subquery evaluated once, with a Bloom filter |
| Rewrite `NOT IN` + index | 2.8 ms | `USING INDEX idx_orders_customer FOR IN-OPERATOR` |
| Rewrite `LEFT JOIN` | 164.8 ms | SQLite builds a temporary "automatic covering index" on every run |
| Rewrite `LEFT JOIN` + index | 10.5 ms | search on `idx_orders_customer` |

## What this shows (and what it does not)

- **The index made the biggest difference** (5,280 ms to 3.8 ms with the original query, about 1,400 times faster). The rewrite alone gave about a 100 times speed-up (5,280 ms to 53 ms), because evaluating the subquery once avoids repeated scans. The two together were fastest (2.8 ms, about 1,900 times faster than the original).
- The original query was slow because of the missing index on a foreign key. The AI's rewrite helps, but the real problem is access path, not the way the SQL is written.
- **Cost of the index** (measured in Claude's test environment, not on Loriynne's notebook): the file grows from 35.2 MB to 37.4 MB (about 6%), and inserting 50,000 orders took about 211 ms instead of 175 ms (about 20% slower). The insert times were not saved to an output file; the file sizes match `shop.db` and `shop_indexed.db`.
- **Limits.** One machine for the final timing, one database, one run of each version. A different SQLite version may choose another plan (for example, it may build an automatic index even for the original query); here the two versions tested (3.53.1 and 3.50.4) gave identical plans. This tests a single SQLite file only; it does not cover distribution, where moving data between sites also costs time (Lecture 03).

## Follow-ups

None were sent.

## What was changed by hand

Nothing was changed by hand in this run.
