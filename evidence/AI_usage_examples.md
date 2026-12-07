# AI usage examples (evidence for the assignment)

Four examples, two per tool. In each one the AI wrote text, we ran and tested everything ourselves, and the files listed show the prompt, the AI's answer and our check. Times are from the machine named in each file and only compare within one machine.

## Example 1 - Claude, Prompt C, Q3 (subquery): the AI chose an interpretation

- **Prompt:** Q3 asked for customers who spent more than "the average customer" in 2025.
- **AI output:** the query compares each customer with the average spend of customers who bought in 2025, and excludes cancelled orders, although only Q5 asked for that.
- **Our check:** the query passed all tests (tiny database and plain-Python comparison). We then counted the results under three readings with `clean_run/q3_variants.py` (output in `clean_run/output_q3_variants.txt`): 776 customers above the average of buyers (Claude's choice), 1,184 above the average over all 5,000 customers, and 779 if cancelled orders are included.
- **Decision:** we kept the query as returned and documented the choice.
- **Files:** `evidence/claude_clean/C_queries.md`, `clean_run/queries.sql` (Q3).

## Example 2 - Claude, Prompt D, Q4: the optimization advice made the query slower

- **Prompt:** optimize the slowest query (Q4, top-10 products) using its real `EXPLAIN QUERY PLAN`.
- **AI output:** a rewritten query and a covering index on `order_items (product_id, order_id, quantity)`.
- **Our check:** same rows in all versions. The rewrite was faster (800.9 to 345.3 ms in run 1). The covering index made the original and the rewrite slower in all three runs (for example, in run 3: 792 to 2,163 ms and 360 to 3,600 ms). The plan still shows the temporary B-tree for GROUP BY that the AI expected to disappear.
- **Decision:** the covering index was not applied.
- **Files:** `evidence/claude_clean/D_optimize.md`, `clean_run/output_compare_loriynne.txt`, `output_compare_loriynne_run2.txt`, `output_compare_loriynne_run3.txt`.

## Example 3 - ChatGPT, Prompt C, Q2: wrong result about cancelled orders

- **AI output:** Q2 counted cancelled orders in the number of orders but excluded them from the revenue.
- **Our check:** the test on the small hand-made database failed for Q2 (5 of 6 queries passed).
- **Fix:** one follow-up prompt asked to exclude cancelled orders from both the count and the revenue. After it, 6 of 6 passed on the small and on the full database.
- **Files:** `evidence/chatgpt/C_queries.md`, `evidence/chatgpt/query_correctness_results.txt`, `evidence/chatgpt/query_correctness_final_results.txt`, `evidence/chatgpt/full_database_verification.txt`.

## Example 4 - ChatGPT, Prompt D: the "optimized" query was the same query plus an index

- **AI output:** `queries_optimized_chatgpt.sql` keeps the NOT EXISTS query unchanged and adds `CREATE INDEX idx_orders_customer_id ON orders(customer_id)`.
- **Our check:** in ChatGPT's own run the time went from 3,712.725 ms to 4.561 ms with the index (without it, 3,949 ms). In the controlled comparison of six versions on one computer, NOT EXISTS + index was the fastest: 3,781.660 ms to 1.594 ms.
- **Files:** `evidence/chatgpt/D_optimize.md`, `evidence/chatgpt/optimization_results.txt`, `evidence/chatgpt/combined_comparison_results.txt`, `evidence/chatgpt/compare_both_tools.py`.
