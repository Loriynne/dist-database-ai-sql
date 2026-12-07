# Prompt D: optimization of the slowest query (Claude, clean run)

- **Tool / model:** Claude Sonnet 5.5, same agent conversation (see `README.md`)
- **Date:** 2026-12-04
- **Time spent:** about 15 min of Loriynne's total of about 30 min for the rerun and check on 2026-12-05 (three runs of `compare.py` and reading the outputs; split across files A to D by her estimate).

## Query chosen

Q4 (10 best-selling products with category) was the slowest of the six: median 611 ms in the timing of all queries (`output_timing_all_queries.txt`), 544 and 550 ms in two later runs of `compare.py`.

## Prompt (exact text, preceded in the real message by the extra line described in README.md)

```
Here is a query and the output of EXPLAIN QUERY PLAN for it:
SELECT p.product_id, p.name AS product, cat.name AS category,
       SUM(oi.quantity) AS units_sold
FROM order_items oi
JOIN orders o      ON o.order_id = oi.order_id
JOIN products p    ON p.product_id = oi.product_id
JOIN categories cat ON cat.category_id = p.category_id
WHERE o.status <> 'cancelled'
GROUP BY p.product_id, p.name, cat.name
ORDER BY units_sold DESC, p.product_id
LIMIT 10;
SCAN oi
SEARCH o USING INTEGER PRIMARY KEY (rowid=?)
SEARCH p USING INTEGER PRIMARY KEY (rowid=?)
SEARCH cat USING INTEGER PRIMARY KEY (rowid=?)
USE TEMP B-TREE FOR GROUP BY
USE TEMP B-TREE FOR ORDER BY
Suggest an optimized version. Keep the result identical. Explain what you changed and why, and list any index you recommend as a separate CREATE INDEX statement.
```

The query and plan are the real ones from this run's database.

## Output (summary; SQL in `../../clean_run/queries_optimized.sql`)

1. **Main rewrite (`Q4_rewrite`):** aggregate `order_items` joined to `orders` by `product_id` only, take the top 10 inside a subquery, then join `products` and `categories` for those 10 rows. Reason given: about 500 integer groups instead of grouping about 600,000 rows by three columns, and 10 lookups instead of 600,000.
2. **Optional second tweak (`Q4_notin`):** replace the join to `orders` with `order_id NOT IN (SELECT order_id FROM orders WHERE status = 'cancelled')`. The agent wrote that it had not benchmarked it.
3. **Index recommended:** `CREATE INDEX idx_order_items_product_covering ON order_items (product_id, order_id, quantity);` to avoid the temp B-tree for GROUP BY.
4. **Plan it expected (not run):** temp B-tree for GROUP BY and the per-row lookups into `products` and `categories` gone.

## Follow-ups

None were sent.

## Our test (`compare.py`)

Same rows as the original: **True for all six variants**, on both machines. Median of 4 runs after discarding the first.

**Loriynne's computer** (Windows; the Python and SQLite versions of these runs were not saved with the outputs; the data are identical to the Claude workspace: same row counts and same `SUM(quantity*unit_price_cents)` = 4,208,116,718). Outputs: `output_compare_loriynne.txt` (run 1), `output_compare_loriynne_run2.txt` (run 2) and `output_compare_loriynne_run3.txt` (run 3).

| Variant | Run 1 | Run 2 | Run 3 |
| --- | --- | --- | --- |
| original | 801 ms | 1,740 ms | 792 ms |
| rewrite | 345 ms | 1,111 ms | 360 ms |
| NOT IN variant | 382 ms | 1,311 ms | 397 ms |
| original + covering index | 2,214 ms | 7,088 ms | 2,163 ms |
| rewrite + covering index | 1,831 ms | 5,639 ms | 3,600 ms |
| NOT IN + covering index | 205 ms | 684 ms | 667 ms |

Index build time: 461 ms, 1,236 ms and 434 ms. Run 2 was slower on every variant (the original took 1,740 ms against about 800 ms in runs 1 and 3), so the computer was probably busier; we did not check the cause. Compare variants only within a run, not across runs.

Within each run (ratios to the original, or to the rewrite where stated):

- Rewrite faster than the original: 2.3 times (run 1), 1.6 times (run 2), 2.2 times (run 3). Same direction in all three runs.
- Covering index on the original: slower by 2.8, 4.1 and 2.7 times. Covering index on the rewrite: slower by 5.3, 5.1 and 10.0 times. Slower in all three runs.
- NOT IN plus the covering index: the fastest variant in run 1 (205 ms) and run 2 (684 ms), but **not in run 3**, where it took 667 ms, only 1.2 times faster than the original and 1.9 times slower than the rewrite alone (360 ms). This result is not stable.

**Claude workspace** (outputs `output_compare.txt` and `output_compare_run2.txt`), two runs, used as a second set:

| Variant | Run 1 | Run 2 |
| --- | --- | --- |
| original | 544 ms | 550 ms |
| rewrite | 301 ms | 316 ms |
| NOT IN variant | 370 ms | 302 ms |
| original + covering index | 699 ms | 741 ms |
| rewrite + covering index | 447 ms | 518 ms |
| NOT IN + covering index | 160 ms | 160 ms |

Index build time: 314 ms and 415 ms.

Note: `output_compare_run2.txt` appears to come from an earlier version of `compare.py` that printed only some plan lines.

## Checking the AI's claims

Numbers are Loriynne's computer (run 1 / run 2 / run 3) first, Claude workspace in brackets.

| Claim | Result |
| --- | --- |
| The rewrite returns the same result | Correct. |
| The rewrite is faster | Correct: 2.3, 1.6 and 2.2 times faster (801 to 345 ms; 1,740 to 1,111 ms; 792 to 360 ms) [1.7 to 1.8 times: 544 to 301 ms; 550 to 316 ms]. |
| The per-row lookups into `products` and `categories` disappear | Correct (the plan shows them after `SCAN t`, on 10 rows). |
| "The large temp B-tree for GROUP BY ... should be gone" with the rewrite | **Wrong without the index.** The plan of the rewrite still has `USE TEMP B-TREE FOR GROUP BY`, on both machines. It disappears only when the covering index exists. The agent also said it had not run the plan. |
| The covering index helps | **Wrong in our test.** It made the original slower in every run (801 to 2,214 ms; 1,740 to 7,088 ms; 792 to 2,163 ms) and the rewrite slower in every run (345 to 1,831 ms; 1,111 to 5,639 ms; 360 to 3,600 ms) [544 to 699 and 301 to 447 ms; second run 550 to 741 and 316 to 518 ms], even though the plan then reads `SCAN oi USING COVERING INDEX`. We did not test why; a possible reason is that the 600,000 lookups into `orders` remain and now arrive in an order that is worse for them. Treat this as a hypothesis. |
| The NOT IN idea is worth trying (stated as untested) | Partly right: alone it was no clear gain (382 ms against 345 ms for the rewrite; 1,311 against 1,111; 397 against 360) [370 and 302 ms, noisy]. **Combined with the covering index it was the fastest variant in runs 1 and 2 (205 ms and 684 ms, 3.9 and 2.5 times faster than the original) and in both Claude workspace runs (160 ms, about 3.4 times), but not in run 3 (667 ms against 360 ms for the rewrite alone).** We cannot say this combination is reliably better. |

## What this shows (use in Part C)

- The AI produced a correct rewrite and correct reasoning about why it should help; the rewrite alone gave a real gain.
- Its index advice, the part that sounded most standard, was not safe to apply without measuring: the index made the query slower in all five runs on both machines.
- The combination of the NOT IN idea (which the AI had labeled as untested) with the index was the best variant in four of five runs, but not in run 3, so it is a candidate that needs more careful measurement, not a result.
- Both the "expected plan" and the index recommendation needed `EXPLAIN QUERY PLAN` and timing to evaluate, and one run was not enough to judge the last point.

## Limits

- One database, two machines (Loriynne's computer and the Claude workspace); the same pattern appeared on both, but the sizes of the effects differ (the index made the query 2.8 times slower on Loriynne's computer, 1.3 times slower in the Claude workspace), so the numbers depend on the machine.
- Timings vary between runs: on Loriynne's computer run 2 was about twice as slow as runs 1 and 3 on every variant, and the NOT IN plus index variant changed rank between runs. Only comparisons inside one run are reliable, and two or three runs per machine is a small sample.
- SQLite is single-site. This tests local query optimization only; distributed optimization (data localization, join ordering across sites, shipping cost) is not tested here (Lecture 03).
