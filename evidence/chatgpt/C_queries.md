# Experiment C – AI-Assisted SQL Query Generation

## 1. Experiment Information

- AI Tool: ChatGPT
- Model: To be confirmed
- Date: December 5, 2026
- Python Version: 3.13.5
- SQLite Version: 3.49.1
- Objective: Generate, execute and evaluate SQL queries
  from natural-language questions.

## 2. Common Database Selection

Both team members agreed to use the Claude-generated
schema and dataset for Experiments C and D.

Although both generated databases passed their executed
validation tests, Claude's schema was selected because
it contains the city, country and category attributes
required for the six analytical questions.

### Common Database Details

| Parameter | Value |
|---|---:|
| Customers | 5,000 |
| Products | 500 |
| Orders | 200,000 |
| Order items | 597,020 |
| Total records | 802,520 |
| Total order amount | 313065418.53 |
| Foreign key violations | 0 |
| Inconsistent order totals | 0 |
| Additional indexes | None |

## 3. Original Prompt

Here is the final schema:

The complete schema supplied to ChatGPT is preserved
in the repository's schema.sql file.

Write one SQLite query for each question. Return the
SQL for each question with one line explaining it,
and nothing else.

1. (join) List the ten most recent orders with the customer name and city.
2. (aggregation) For each country, how many orders and what total revenue in 2025?
3. (subquery) Which customers spent more than the average customer in 2025?
4. (top-N) What are the 10 best-selling products by quantity, with their category?
5. (date filter) How many orders were placed in each month of 2025, excluding cancelled orders?
6. (anti-join) Which customers have never placed an order?

## 4. Original AI Response

The six original SQL queries are preserved in:

[queries_original_chatgpt.sql](queries_original_chatgpt.sql)

Only descriptive comments identifying the questions
were added. The SQL statements were not modified.

## 5. Original Query Execution

All six original SQL queries executed successfully
against the common database without syntax errors.

| Query | Rows Returned | Initial Execution Time | Result |
|---|---:|---:|---|
| Q1 | 10 | 90.35 ms | PASS |
| Q2 | 6 | 71.73 ms | PASS |
| Q3 | 814 | 126.57 ms | PASS |
| Q4 | 10 | 1032.99 ms | PASS |
| Q5 | 12 | 135.98 ms | PASS |
| Q6 | 250 | 198.72 ms | PASS |

Supporting evidence:

- [run_queries_chatgpt.py](run_queries_chatgpt.py)
- [query_execution_results.txt](query_execution_results.txt)

The saved output contains a second execution run.

## 6. Small Dataset Correctness Testing

A small in-memory SQLite database was created using
four customers, three products, six orders and six
order items.

Expected results were calculated manually before
comparing them with the AI-generated SQL results.

| Query | Original Correctness Result |
|---|---|
| Q1 | PASS |
| Q2 | FAIL |
| Q3 | PASS |
| Q4 | PASS |
| Q5 | PASS |
| Q6 | PASS |

Total passed: 5/6 (83.33%).

### Identified Logical Discrepancy

For Q2, the expected Canadian result was:

('Canada', 3, 360.0)

The actual AI-generated result was:

('Canada', 4, 360.0)

The original query excluded cancelled orders from
revenue but included them in the order count.

This was a mismatch with the agreed interpretation
that both calculations should exclude cancelled orders.

The original natural-language question did not
explicitly specify this requirement.

Supporting evidence:

[query_correctness_results.txt](query_correctness_results.txt)

## 7. Follow-up Prompt and AI Response

### Follow-up Prompt

During correctness testing, Q2 returned 4 orders and a
total revenue of 360.00 for Canada, whereas the expected
result was 3 orders and a total revenue of 360.00. The
difference is caused by a cancelled order being included
in the order count.

Correct Q2 so that cancelled orders are excluded from
both the order count and total revenue. Keep the
remaining requirements unchanged.

Return only the corrected SQL query and one line
explaining the correction.

### Corrected AI Response

```sql
SELECT c.country,
       COUNT(o.order_id) AS order_count,
       ROUND(SUM(o.total_amount), 2) AS total_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_date >= '2025-01-01'
  AND o.order_date < '2026-01-01'
  AND o.status <> 'cancelled'
GROUP BY c.country;
```

### Correction Justification

The cancellation filter was moved into the WHERE
clause so that cancelled orders are excluded from
both aggregate calculations.

The other five original queries remained unchanged.

The final SQL queries are preserved in:

[queries_final_chatgpt.sql](queries_final_chatgpt.sql)

## 8. Corrected Query Validation

| Query | Original Small Dataset | Corrected Small Dataset | Full Database Verification |
|---|---|---|---|
| Q1 | PASS | PASS | PASS |
| Q2 | FAIL | PASS | PASS |
| Q3 | PASS | PASS | PASS |
| Q4 | PASS | PASS | PASS |
| Q5 | PASS | PASS | PASS |
| Q6 | PASS | PASS | PASS |

The corrected small-dataset pass rate improved from
83.33% to 100%.

Independent Python calculations were also performed
on the full common database to verify the actual
result values of all six corrected queries.

All six full-database verification tests passed.

Supporting evidence:

- [test_queries_chatgpt.py](test_queries_chatgpt.py)
- [query_correctness_final_results.txt](query_correctness_final_results.txt)
- [verify_full_database.py](verify_full_database.py)
- [full_database_verification.txt](full_database_verification.txt)

## 9. Formal Performance Measurement

Each final query was executed five times using
time.perf_counter(). The first measurement was
discarded, and the median of the remaining four
measurements was calculated in milliseconds.

| Query | Rows Returned | Median Execution Time |
|---|---:|---:|
| Q1 - Join | 10 | 66.13 ms |
| Q2 - Aggregation | 6 | 64.71 ms |
| Q3 - Subquery | 814 | 138.48 ms |
| Q4 - Top-N | 10 | 613.30 ms |
| Q5 - Date filter | 12 | 62.00 ms |
| Q6 - Anti-join | 250 | 186.00 ms |

The slowest ChatGPT query was Q4.

However, Experiment D will use the same original
Q6 query as the Claude experiment to maintain a
controlled comparison between the two AI tools.

Supporting evidence:

- [timing_chatgpt.py](timing_chatgpt.py)
- [timing_results.txt](timing_results.txt)

## 10. Limitations and Assumptions

- Q2 initially applied different cancellation rules
  to order count and revenue.
- Q3 calculates average spending among customers
  with non-cancelled purchases in 2025, rather than
  including customers with zero spending.
- Q4 excludes cancelled orders but includes pending
  orders in the product sales calculation.
- Q5 does not generate rows for months with zero
  qualifying orders, although all 12 months were
  present in the full dataset.
- Successful SQL execution alone does not establish
  logical correctness.
- Execution times depend on the hardware and
  software environment.

## 11. Overall Evaluation

ChatGPT generated six executable SQL queries covering
joins, aggregation, subqueries, top-N retrieval,
date filtering and anti-joins.

Five of the six original queries passed the
small-dataset correctness test. One logical discrepancy
was identified in the treatment of cancelled orders.

A targeted follow-up prompt corrected the issue,
after which all six queries passed both small-dataset
testing and independent full-database verification.

The experiment demonstrates the usefulness of AI
for SQL generation while highlighting the importance
of human review, explicit business requirements
and independent correctness testing.

## 12. Time Spent

Total experiment duration: To be recorded.
