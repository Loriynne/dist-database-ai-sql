# AI-Assisted SQL Query Generation and Optimization (Option 3)

CSCI 7785 Distributed Database Systems, mini research and programming project.
Online-shop database in SQLite, built and tested with Python 3 (standard library only). No installation is needed: `sqlite3` comes with Python.

This folder is the Claude side of the experiment (Loriynne). The ChatGPT side (Sammani) is in `evidence/chatgpt/`.

## Files

| File | What it is |
| --- | --- |
| `schema.sql` | CREATE TABLE statements (customers, products, orders, order_items) |
| `generate_data.py` | Builds `shop.db` from `schema.sql` and fills it (seed 42) |
| `checks.py` | The checks table for the generated data |
| `queries_original.sql` | First version of the six queries |
| `queries_final.sql` | Final six queries (Q2, Q3 and Q4 exclude cancelled orders) |
| `test_queries.py` | Tests on a tiny hand-made database and against plain Python on the full database |
| `timing.py` | Timing helper: 5 runs, first discarded, median of 4 (ms) |
| `queries_optimized.sql` | Optimized versions of Q6 and the recommended index |
| `compare.py` | Original vs rewrites vs rewrites + index: same rows, query plan, time |
| `evidence/claude/` | Prompts, outputs, tests and our evaluation (A to D) and raw outputs |
| clean run (`clean_run/` and its evidence folder) | Clean second run of the Claude prompts; this is the main Claude evidence (see its README) |

`shop.db` is not committed (it is about 35 MB); it is created by `generate_data.py`.

## How to run

Run these in this folder, in this order:

```
python generate_data.py
python checks.py
python test_queries.py queries_final.sql
python timing.py queries_final.sql
python compare.py
```

## Sample output

`python generate_data.py`

```
customers         5000 rows
products           500 rows
orders          200000 rows
order_items     597020 rows
done in 3.2 s
```

`python test_queries.py queries_final.sql` ends with `ALL PASS`.

`python compare.py` (Q6, Python 3.14.6, SQLite 3.50.4; your times will differ; shortened, the script also prints the reference row count and the query plans):

```
original (NOT EXISTS)        same rows: True  median    5279.9 ms
original + index             same rows: True  median       3.8 ms
rewrite NOT IN               same rows: True  median      53.1 ms
rewrite NOT IN + index       same rows: True  median       2.8 ms
rewrite LEFT JOIN            same rows: True  median     164.8 ms
rewrite LEFT JOIN + index    same rows: True  median      10.5 ms
```

On Windows, use `py` instead of `python` if `python` is not found.

## Versions

Final results and timings: Python 3.14.6, SQLite 3.50.4 (Windows). A first run in another environment (Python 3.13.18, SQLite 3.53.1) produced the same row counts, the same checks and the same query plans, with different absolute times. To see your own versions: `python --version` and `python -c "import sqlite3; print(sqlite3.sqlite_version)"`.

A different Python version can change the random numbers. After building the database on a new machine, check that the row counts and `SELECT SUM(total_amount) FROM orders` match before comparing timings.

## AI use

Schema, generator, queries and the optimization were produced with Claude (claude.ai, Claude Sonnet 5.5) and then tested as described in `evidence/claude/`. Every query was checked on a tiny database with known answers and against a plain Python calculation. The reference run was done in the planning session; the clean run was done by an agent started from that session (see the README in the clean-run evidence folder).
