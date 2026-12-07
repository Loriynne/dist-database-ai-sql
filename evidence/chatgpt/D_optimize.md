# Experiment D – AI-Assisted Query Optimization

## 1. Experiment Information

- AI Tool: ChatGPT
- Model: GPT-6.2 (self-reported in the original conversation; historical model version not independently verified)
- Date: December 5, 2026
- Python Version: 3.13.5
- SQLite Version: 3.49.1
- Database: Agreed common database
- Objective: Improve SQL query performance while
  preserving identical query results.

## 2. Query Selection

The original Q6 anti-join query from the Claude
experiment was selected as the common optimization
baseline.

Although Q4 was the slowest ChatGPT-generated query,
both AI tools were given the same original Q6 query
to maintain a controlled comparison.

The common database contained 5,000 customers and
200,000 orders, with 250 customers having no orders.

## 3. Original Prompt

Here is a query and the output of EXPLAIN QUERY PLAN for it:

```sql
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id)
ORDER BY c.customer_id;
```

EXPLAIN QUERY PLAN:

```text
(3, 0, 216, 'SCAN c')
(6, 0, 0, 'CORRELATED SCALAR SUBQUERY 1')
(10, 6, 216, 'SCAN o')
```

Suggest an optimized version. Keep the result identical.
Explain what you changed and why, and list any index
you recommend as a separate CREATE INDEX statement.

## 4. Original AI Response

### Suggested Optimized Query

```sql
SELECT c.customer_id, c.first_name, c.last_name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;
```

### Recommended Index

```sql
CREATE INDEX idx_orders_customer_id
ON orders(customer_id);
```

The generated SQL is preserved in:

[queries_optimized_chatgpt.sql](queries_optimized_chatgpt.sql)

### Review of the Recommendation

ChatGPT retained the original NOT EXISTS query without
making structural changes to its SQL logic.

The primary optimization recommendation was to create
an index on the customer_id column of the orders table.

## 5. Follow-up Prompts and Responses

No follow-up prompts were required.

The original AI-generated query and recommended index
were tested without modification.

## 6. Experimental Methodology

The common database was opened in read-only mode and
copied into a temporary in-memory SQLite database.

No additional indexes existed before the experiment.

Three versions were evaluated:

1. Original query without an index.
2. AI-optimized query without an index.
3. AI-optimized query with the recommended index.

Each query was executed five times using
time.perf_counter().

The first execution was discarded, and the median
of the remaining four measurements was reported
in milliseconds.

Query results were compared after sorting to verify
that the optimization preserved identical results.

Index creation time was measured separately.

## 7. Execution Plan Analysis

### 7.1 Original Query Without Index

```text
(3, 0, 216, 'SCAN c')
(6, 0, 0, 'CORRELATED SCALAR SUBQUERY 1')
(10, 6, 216, 'SCAN o')
```

The query scans the customers table and uses a
correlated subquery to search the orders table.

Without an index on orders.customer_id, SQLite
repeatedly scans the orders table to identify
matching customer records.

### 7.2 Optimized Query Without Index

```text
(3, 0, 216, 'SCAN c')
(6, 0, 0, 'CORRELATED SCALAR SUBQUERY 1')
(10, 6, 216, 'SCAN o')
```

The execution plan remains identical to the original
query because the suggested SQL does not introduce
any structural changes.

### 7.3 Optimized Query With Index

```text
(3, 0, 216, 'SCAN c')
(6, 0, 0, 'CORRELATED SCALAR SUBQUERY 1')
(10, 6, 52, 'SEARCH o USING COVERING INDEX idx_orders_customer_id (customer_id=?)')
```

After creating the recommended index, SQLite replaces
the orders table scan with a covering index search.

The index allows SQLite to determine whether a matching
customer_id exists without scanning the orders table.

## 8. Performance Results

### 8.1 Raw Timing Measurements

All measurements are in milliseconds.

Original query:

[3935.136, 3606.989, 3724.221, 3917.585, 3701.229]

Optimized query without index:

[3628.187, 3591.762, 3757.444, 4141.127, 10460.871]

Optimized query with index:

[4.161, 4.461, 4.404, 5.856, 4.66]

### 8.2 Final Performance Comparison

| Query Version | Rows | Median Time (ms) | Identical Results |
|---|---:|---:|---|
| Original without index | 250 | 3712.725 | Yes |
| Optimized without index | 250 | 3949.285 | Yes |
| Optimized with index | 250 | 4.561 | Yes |

- Index creation time: 186.017 ms
- Reported performance speedup: 814.06x

Note on the two comparisons. The 3,712.725 ms to 4.561 ms (814.06x) figures above are from ChatGPT's own run in this prompt, where the original and the optimized query were timed one after the other. The report and `combined_comparison_results.txt` use a separate, controlled run (`compare_both_tools.py`), in which the six versions of the anti-join (NOT EXISTS, NOT IN, LEFT JOIN, each with and without the index) were timed on one computer: NOT EXISTS without the index 3,781.660 ms and with the index 1.594 ms (2,373.10x). Both are medians of 4 runs after discarding the first, but they are different runs, so the absolute times differ; the conclusion is the same (the index is what makes the query fast).
- Execution time reduction: 99.88%
- All results identical: True

Supporting evidence:

- [compare_chatgpt.py](compare_chatgpt.py)
- [optimization_results.txt](optimization_results.txt)

## 9. Correctness Verification

All three query versions returned exactly 250 customers.

The sorted result sets were identical, confirming
that the optimization preserved the original query
results.

Result equivalence: PASS

The original common database remained unchanged
because the index was created only in a temporary
in-memory database.

## 10. Errors and Limitations

No SQL execution errors were identified.

However, the following limitations were observed:

- The AI-generated optimized SQL was structurally
  identical to the original SQL.
- Without indexing, no performance improvement
  was achieved.
- One unindexed execution took 10460.871 ms,
  demonstrating variability in runtime measurements.
- Indexes require additional storage and introduce
  maintenance overhead during database writes.
- The experiment measured query execution performance
  but did not measure index storage requirements or
  write-performance overhead.
- Measurements were performed using an in-memory
  SQLite database copy.
- Absolute timings may differ across hardware,
  software versions and database storage conditions.
- The experiment does not directly evaluate
  distributed communication or network costs.

## 11. Corrections and Justifications

No corrections to the original AI-generated optimization
recommendation were required.

The recommendation was verified through execution-plan
analysis, repeated performance measurements and result
equivalence testing.

The index was created in an isolated database copy
to maintain the original database conditions.

## 12. Overall Evaluation

ChatGPT successfully recommended an index that
substantially improved the performance of a correlated
NOT EXISTS query.

Without the recommended index, the suggested query
did not improve performance because its SQL structure
remained unchanged.

After creating the index, the median execution time
decreased from 3712.725 ms to 4.561 ms, representing
a reported 814.06-fold speedup and a 99.88% reduction
in execution time.

The execution plan confirmed that the improvement
resulted from replacing repeated orders table scans
with a covering index search.

All query results remained identical.

This experiment demonstrates that AI-assisted query
optimization can provide substantial performance
benefits through physical database design, even
without rewriting the original SQL statement.

However, AI recommendations should be validated
through actual execution, query plan analysis and
correctness testing before implementation.

## 13. Time Spent

- Index creation time: 186.017 ms
- Total experiment duration: Not recorded.
