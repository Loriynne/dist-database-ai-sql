# Claude evidence, clean run (second run)

This folder replaces the earlier `evidence/claude/` as the main Claude evidence. The earlier files stay as a **reference version**: they were produced in the planning session, which already contained the project context, so they are not a clean test of the prompts.

## How this run was done (read this before citing it)

- **Model:** Claude Sonnet 5.5.
- **Date:** 2026-12-04.
- **Environment:** a new Claude agent that started with no memory of the project, reached through a subagent call from the planning session. It is **not** a new chat typed by hand in the claude.ai app. The agent got only the prompt text, preceded by one extra line: "Do not use any tools, do not run code, and do not read any files. Reply with your answer as plain text only." That line is the only change to the prompts.
- **One conversation for all four prompts**, in order A, B, C, D, so the agent saw the earlier answers (as the master plan intends).
- **No follow-up prompts were sent.** Prompt C received the schema returned by Prompt A pasted in place of the placeholder. Prompt D received the real slowest query and its real `EXPLAIN QUERY PLAN`, taken from this run's database.
- **What was run and by whom:** the agent only wrote text. All code was first run in the Claude workspace (Python 3, SQLite) by the planning session, not by the agent. Loriynne then reran `generate_data.py`, `checks.py`, `test_queries.py` and `compare.py` on her own computer on 2026-12-05: the data and the checks were identical, all tests passed, and the timings are in `D_optimize.md`.

## Files

| File | Content |
| --- | --- |
| `A_schema.md` | Prompt A, answer, what was tested |
| `B_generator.md` | Prompt B, answer, checks |
| `C_queries.md` | Prompt C, answer, test results |
| `D_optimize.md` | Prompt D, answer, claim-by-claim check, timings |
| `../../clean_run/` | All code and raw outputs (`schema.sql`, `generate_data.py`, `checks.py`, `test_queries.py`, `compare.py`, `queries.sql`, `queries_optimized.sql`, `output_*.txt`) |

## Main differences from the reference run (useful for Part C)

- Different schema: 6 tables (adds `addresses` and `categories`), prices in integer cents, no stored order total, five statuses (adds `paid`).
- Different slowest query: Q4 (top-10 products), not the anti-join. The LEFT JOIN anti-join was fast because SQLite built an automatic covering index and a Bloom filter on its own.
- The same pattern appeared in both runs: the AI's first queries were correct, and the main performance advice needed testing. In this run the advice to add a covering index made the query slower.

## Still to do by a person

- Read the code (`generate_data.py` and the six queries) so every part can be explained.
