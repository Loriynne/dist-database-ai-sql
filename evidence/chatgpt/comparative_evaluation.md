# Comparative Evaluation – ChatGPT vs Claude

## 1. Experimental Environment

- Date: December 5, 2026
- Operating system: Windows
- Python version: 3.13.5
- SQLite version: 3.49.1
- Database: Shared Claude-generated database
- Database storage during testing: In-memory copy
- Customers: 5,000
- Orders: 200,000
- Expected result: 250 customers without orders

All query versions were evaluated on the same computer
and database under the same measurement methodology.

Each version was executed five times. The first
measurement was discarded, and the median of the
remaining four measurements was reported.

## 2. Schema and Data Generation Comparison

| Criterion | ChatGPT | Claude |
|---|---:|---:|
| Customers | 5000 | 5000 |
| Products | 500 | 500 |
| Orders | 200000 | 200000 |
| Order items | 600342 | 597020 |
| Generation time on the same PC | 7.26 s | 5.30 s |
| Top 500 customers' order share | 50.00% | 50.30% |
| Top 20 products' item share | 29.99% | 29.60% |
| Cancelled orders | 2.01% | 2.02% |
| Inactive customers | 5.00% | 5.00% |
| Foreign key violations | 0 | 0 |

Both tools generated functional schemas and datasets.

ChatGPT produced data distributions closer to the
requested numerical targets. However, Claude's schema
included city, country and category attributes required
for the planned analytical queries.

Both team members therefore agreed to use Claude's
database for Experiments C and D.

## 3. SQL Generation and Correctness

Both AI tools generated six executable SQL queries.

ChatGPT's original Q2 included cancelled orders in
the order count but excluded them from revenue.

Claude's original Q2, Q3 and Q4 included cancelled orders
in revenue, customer spending and units sold calculations.

These differences resulted from ambiguity in the
original natural-language questions.

ChatGPT's Q2 was corrected through a follow-up prompt.
Claude's Q2, Q3 and Q4 were corrected manually.

All final queries passed their respective correctness
tests. The original ChatGPT queries passed five of
six tests under the agreed business interpretation,
while the corrected queries passed six of six.

Claude's original tests used the interpretation
implemented by its original queries. Therefore,
original correctness pass rates are not directly
comparable between the tools.

Both tools calculated average customer spending
using customers with qualifying purchases rather
than including customers with zero spending.

## 4. Optimization Strategies

ChatGPT retained the original correlated NOT EXISTS
query and recommended an index on orders.customer_id.

Claude recommended NOT IN and LEFT JOIN alternatives
in addition to indexing the original query.

Both tools recommended an index on the same column.
The index names differed, but the indexed column
and access strategy were equivalent.

## 5. Controlled Performance Comparison

| Query Version | Median (ms) | Speedup | Time Reduction |
|---|---:|---:|---:|
| Original NOT EXISTS | 3781.660 | 1.00x | 0.00% |
| Claude NOT IN without index | 49.520 | 76.37x | 98.69% |
| Claude LEFT JOIN without index | 202.414 | 18.68x | 94.65% |
| Shared NOT EXISTS with index | 1.594 | 2373.10x | 99.96% |
| Claude NOT IN with index | 2.830 | 1336.23x | 99.93% |
| Claude LEFT JOIN with index | 11.625 | 325.31x | 99.69% |

Index creation time: 99.341 ms.

All six versions returned the same 250 customers.
Sorted result equivalence passed for every version.

## 6. Execution Plan Analysis

The original NOT EXISTS query repeatedly scanned
the orders table through a correlated subquery.

The NOT IN rewrite evaluated an uncorrelated
subquery and used a Bloom filter.

The unindexed LEFT JOIN used an automatic covering
index created by SQLite.

After adding the recommended explicit index,
NOT EXISTS used a covering index search.

NOT IN used the index for the IN operator,
while LEFT JOIN used an indexed lookup.

The indexed NOT EXISTS query achieved the lowest
observed median execution time in this environment.

## 7. Limitations

- The experiments used one synthetic online-shop
  database and a local SQLite environment.
- Indexed query measurements were very small and
  may be affected by runtime variability.
- Different hardware and SQLite versions may
  produce different relative performance results.
- The two tools' original correctness tests did
  not use completely identical interpretations.
- Index storage and write maintenance overhead
  were not measured in this controlled comparison.
- Distributed communication, fragmentation and
  network costs were not experimentally evaluated.
- A fixed benchmark execution order was used.

## 8. Overall Findings

Both AI tools successfully supported database
schema generation, synthetic data generation,
SQL generation and query optimization.

Claude provided a schema better suited to the
planned analytical requirements and offered more
query optimization alternatives.

ChatGPT generated data distributions closer to
the requested targets and required fewer query
corrections for the agreed cancellation rules.

Both tools identified an effective indexing strategy.

The controlled experiment demonstrated that
indexing the original NOT EXISTS query reduced
median execution time by approximately 99.96%
while preserving identical results.

The findings highlight the importance of explicit
business requirements, human review, correctness
testing and empirical performance measurement.

Neither tool can be considered universally superior
based on this limited experiment.

## 9. Supporting Evidence

- [Combined benchmark script](compare_both_tools.py)
- [Combined benchmark results](combined_comparison_results.txt)
- [Experiment A](A_schema.md)
- [Experiment B](B_generator.md)
- [Experiment C](C_queries.md)
- [Experiment D](D_optimize.md)

## 10. Evidence Documentation Note

The original AI-generated SQL statements and Python scripts are preserved in the supporting evidence files. Accompanying AI explanations were not fully retained or independently verified. The technical explanations in the evaluation documents reflect our review of the generated code and experimental results.
