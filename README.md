# AI-Assisted SQL Query Generation and Optimization (Option 3)

CSCI 7785 Distributed Database Systems, mini research and programming project (Loriynne and Sammani).
Online-shop database in SQLite, built and tested with Python 3 (standard library only). No installation is needed: `sqlite3` comes with Python.

Four prompts (A schema, B data generator, C six SQL questions, D optimize the slowest query) were given to two tools: Claude (Loriynne) and ChatGPT (Sammani). The code was run and tested by us; the AI only wrote text.

## Repository map

| Where | What it is |
| --- | --- |
| `clean_run/` | **Main Claude evidence.** All code and raw outputs of the clean second Claude run (6-table schema, slowest query Q4). |
| `evidence/claude_clean/` | Prompts, answers, tests and evaluation (A to D) of the clean run. Start with its `README.md`. |
| root files (`schema.sql`, `generate_data.py`, `queries_*.sql`, `compare.py`, ...) | Code of the **first (reference) Claude run**. Its database (`shop.db`) is the shared database on which ChatGPT answered prompts C and D, and its slowest query is the anti-join (Q6) used in the controlled comparison. |
| `evidence/claude/` | Prompts, answers and evaluation of the reference run. |
| `evidence/chatgpt/` | Sammani's ChatGPT side: prompts, answers, code, outputs and `comparative_evaluation.md`. |

`shop.db` files are not committed (about 35-40 MB); they are created by `generate_data.py`.

## How to run the clean run (main evidence)

Run these inside `clean_run/`, in this order. Python 3.

```
cd clean_run
python generate_data.py
python checks.py
python test_queries.py queries.sql
python timing.py queries.sql
python compare.py
python q3_variants.py
```

On Windows, use `py` instead of `python` if `python` is not found.

### Sample inputs and expected output

- Input to the tests: `queries.sql` (the six questions Q1 to Q6, each one preceded by `-- Q1` ... `-- Q6`) and a tiny hand-made database built inside `test_queries.py`, whose right answers were worked out by hand first.
- `python generate_data.py` (seed 42, about 4 s) prints the row counts: customers 5,000, addresses 6,923, categories 10, products 500, orders 200,000, order_items 607,754, and the sanity checks (50.1% of orders from the top 10% of customers, 28.9% of items from the top 20 products, 2.0% cancelled orders, 5.0% of customers with no orders).
- `python test_queries.py queries.sql` prints PASS for Q1 to Q6 on the tiny database, PASS for Q1 to Q6 against a plain-Python calculation on the full database, and ends with `ALL PASS`.
- `python compare.py` (Q4; the times below are from Loriynne's computer, run 1; yours will differ):

```
original                          800.9 ms   same rows: True
rewrite                           345.3 ms   same rows: True
NOT IN variant                    381.5 ms   same rows: True
original + covering index        2214.0 ms   same rows: True
rewrite + covering index         1831.1 ms   same rows: True
NOT IN + covering index           205.2 ms   same rows: True
```

- `python q3_variants.py` prints how many customers are above "the average customer" under three readings of Q3: 776 (cancelled excluded, average over buyers; the answer Claude gave), 1,184 (average over all 5,000 customers) and 779 (cancelled included). The saved output is `output_q3_variants.txt`.

Raw outputs of our own runs are saved next to the code (`output_*.txt`, `output_*_loriynne*.txt`).

## How to run the reference run and the ChatGPT comparison

Run in the repository root (the first Claude run):

```
python generate_data.py
python checks.py
python test_queries.py queries_final.sql
python compare.py
```

This builds the shared `shop.db`. The ChatGPT scripts in `evidence/chatgpt/` read that `shop.db` from the repository root, for example:

```
python evidence/chatgpt/verify_full_database.py
python evidence/chatgpt/compare_both_tools.py
```

`compare_both_tools.py` times the six versions of the anti-join (NOT EXISTS, NOT IN, LEFT JOIN, each with and without the index) on a read-only in-memory copy; the saved result is `evidence/chatgpt/combined_comparison_results.txt` (median of 4 runs after discarding the first; the NOT EXISTS + index version goes from 3,781.660 ms to 1.594 ms). Other ChatGPT scripts and outputs are described in `evidence/chatgpt/comparative_evaluation.md`.

## Versions

- Claude side: Loriynne's computer (Windows). The Python and SQLite versions of her runs were not saved with the outputs.
- ChatGPT side and the combined comparison: Sammani's computer, Windows, Python 3.13.5, SQLite 3.49.1.

Absolute times differ between machines and only compare within one machine. A different Python version can change the random numbers: after building the database on a new machine, check that the row counts and `SELECT SUM(quantity*unit_price_cents) FROM order_items` (clean run, expected 4208116718) match before comparing timings.

## AI use

- **Claude** (claude.ai, Claude Sonnet 5.5, Loriynne) and **ChatGPT** (Sammani; the model reported itself as GPT-6.2, which we could not verify) are the objects of the experiment. Their prompts and answers are in `evidence/`.
- Claude was run twice. The reference run was done in the planning session, which already had the project context. The clean run was done by a new Claude agent started from that session (details in `evidence/claude_clean/README.md`), and it is not a clean chat typed by hand.
- Claude was also used to help organize, condense and edit the report and this README. We reviewed the text and are responsible for it.
- Every query was checked on a tiny database with known answers and against a plain-Python calculation on the full database.
