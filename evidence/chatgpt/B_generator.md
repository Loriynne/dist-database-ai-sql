# Experiment B – AI-Assisted Data Generation

## 1. Experiment Information

- AI Tool: ChatGPT
- Model: GPT-6.2 (self-reported in the original conversation; historical model version not independently verified)
- Date: December 4, 2026
- Database Engine: SQLite
- Programming Language: Python 3.13.5
- Objective: Generate a large, realistic and reproducible
  dataset using the schema generated in Experiment A.

## 2. Original Prompt

Write one Python 3 script that uses only the standard library (sqlite3, random, datetime).
It must create the file shop.db from the schema above (delete the file first if it exists), call random.seed(42), turn on PRAGMA foreign_keys, and insert data in batches with executemany inside transactions.
Sizes: 5,000 customers, 500 products, 200,000 orders, about 600,000 order items (1 to 6 per order).
Realism: about 10% of customers place about half of all orders; the 20 most popular products make about 30% of the items; about 2% of orders are cancelled; about 5% of customers never order; order dates run from 2022-01-01 to 2026-10-31; some optional columns contain NULL.
If the schema stores an order total, keep it consistent with the order items.
At the end print the row count of every table. It should run in under 3 minutes.

## 3. Original AI Response

The complete original AI-generated Python script is
preserved without modifications in:

[generate_data_chatgpt.py](generate_data_chatgpt.py)

## 4. Follow-up Prompts and Responses

No follow-up prompts were required. The original
AI-generated script executed without modifications.

## 5. Testing and Validation

### 5.1 Row Count Validation

| Table | Expected | Actual | Result |
|---|---:|---:|---|
| customers | 5,000 | 5,000 | PASS |
| products | 500 | 500 | PASS |
| orders | 200,000 | 200,000 | PASS |
| order_items | Approx. 600,000 | 600,342 | PASS |

Total records generated: 805,842.

The order item count exceeded the approximate target
by only 342 records, representing a deviation of 0.057%.

### 5.2 Performance Validation

- Maximum permitted runtime: 180 seconds
- Actual measured runtime: 7.2563633 seconds
- Measurement method: PowerShell Measure-Command
- Result: PASS

### 5.3 Database Integrity

```text
Foreign key violations: []
Database integrity: ok
Minimum and maximum items per order: (1, 6)
Orders without items: 0
```

All four database integrity checks passed.

### 5.4 Dataset Realism

| Validation Criterion | Expected | Actual | Result |
|---|---|---|---|
| Top 500 customers' order share | Approx. 50% | 50.00% | PASS |
| Top 20 products' item share | Approx. 30% | 29.99% | PASS |
| Cancelled orders | Approx. 2% | 2.01% | PASS |
| Inactive customers | Approx. 5% | 5.00% | PASS |
| Earliest order date | 2022-01-01 | 2022-01-01 | PASS |
| Latest order date | 2026-10-31 | 2026-10-31 | PASS |
| Optional NULL values | Present | Present | PASS |

### Optional NULL Values

```text
NULL phone numbers: 765
NULL addresses: 510
NULL descriptions: 78
```

Total NULL values across the tested optional columns:
1,353.

### 5.5 Invalid Data Validation

```text
Negative product prices: 0
Negative stock quantities: 0
Invalid item quantities: 0
Negative item prices: 0
Invalid order statuses: 0
Invalid order dates: 0
```

No invalid records were identified by the six executed
validation queries.

### 5.6 Reproducibility Testing

The SHA-256 hash of the generated database was recorded.
The original Python script was executed again, and the
SHA-256 hash of the regenerated database was compared
with the original hash.

PowerShell comparison:

```powershell
$hashBefore -eq $hashAfter
```

Actual output:

```text
True
```

Result: PASS

Both database files were byte-for-byte identical in the
tested environment, confirming reproducibility.

### 5.7 Order Total Consistency

Not applicable. The generated schema does not store
an order total column.

## 6. Errors and Limitations

No execution errors or failed validation tests were
identified.

The following observations were made:

- The script imports os in addition to the three
  modules explicitly listed in the prompt. However,
  os is also part of the Python standard library.
- The generated dataset inherits the schema limitations
  identified in Experiment A, including the absence
  of separate city, country and category columns.
- The script deletes an existing shop.db file before
  generating a new database. Therefore, it was executed
  in an isolated directory to protect existing project
  databases.

## 7. Corrections and Justifications

No corrections to the original AI-generated script
were required.

The script was executed in the evidence/chatgpt
directory to prevent overwriting the teammate's database.

## 8. Overall Evaluation

ChatGPT successfully generated a functional Python
script that produced 805,842 records in approximately
7.26 seconds without requiring code modifications.

The generated dataset satisfied the required table
sizes, referential integrity, customer order distribution,
product popularity distribution, cancellation rate,
inactive customer percentage and date range.

Reproducibility was confirmed through SHA-256 hash
comparison. All executed validation tests passed.

However, the generated dataset inherits the limitations
of the original schema, demonstrating that successful
data generation does not necessarily guarantee suitability
for every subsequent analytical requirement.

## 9. Time Spent

- Script execution time: 7.2563633 seconds
- Total experiment duration: Not recorded.
