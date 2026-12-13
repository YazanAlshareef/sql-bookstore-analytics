# Improvement log

## 2026-11-15, cycle 1

Baseline: 3 tests pass on main (1487b14).

### Done this cycle (branches awaiting review, not merged)

No product behaviour changes, except that `seed.py` now exits non-zero on more conditions.

| Item | Branch | Commit | Result |
|---|---|---|---|
| README quick start command was split across two lines and failed when copied (README.md:33-34). Docs only. | fix/readme-quickstart | 39f7d8b | README quick start command only |
| New test that each sample output block in the query files matches the real query output. Tests only. | test/sample-output-matches | 258eef8 | tests 3 to 4. A mutation check showed the new test fails when a sample block is corrupted. |
| Seed self-check now covers ledger rows, line counts and order dates. Counts are hardcoded (3186 order items, 3389 movements). | test/seed-check-ledger | 59e2794 | `seed.py` exits non-zero on more conditions |

Each branch holds one commit on top of main.

### Known limit

The hardcoded counts mean a change to the data generator will fail the seed until the counts are updated.

### Not verified

- `run.ps1` was not run under PowerShell.
- CI was not run.

### Backlog, top 5 not yet done

1. README contradicts itself about Linux testing (README.md:47 and ci.yml:7 versus README.md:179). Effort S, risk low. Done 2026-12-12.
2. Date range in the docs does not match the data (README.md:44 and WALKTHROUGH.md:26 versus seed.py:21, :98-101, :134). Effort S, risk low. Done 2026-12-12: checked against bookstore.db (orders 2024-01-02..2025-12-31, joins 2023-07-01..2025-11-29, movements 2023-12-01..2025-12-31).
3. Architecture diagram contradicts its caption about CI running run.ps1 (docs/diagrams/architecture.md:25 versus :28 and ci.yml:13-15). The file is on the `docs/diagrams` branch. Effort S, risk low.
4. "first 10 of 15 rows" and "first 10 of 20 rows" are LIMIT caps, not row counts (queries/14_low_stock_reorder.sql:28, queries/19_stock_ledger_best_seller.sql:17, run_queries.py:58). Effort S, risk low. Removing the LIMIT changes output. Done 2026-12-12: the LIMIT stays; the sample note and the console line now say "capped by LIMIT n" when the query's final LIMIT cut the result.
5. Ledger quantity is not tied to the order line quantity, and the README does not list this gap (schema.sql:89, :93, :106, README.md:143). Effort S for docs, M for a trigger.

### Diagrams

Diagrams live on the `docs/diagrams` branch, in `docs/diagrams/` (architecture.md, build-and-query-flow.md, er-diagram.md). They are not on main.

### Lessons

- The sample-output test was checked by corrupting a sample block. It failed as it should.
- Hardcoded counts in the seed check catch generator changes, and also make those changes need a second edit.

### Status

All branches are local. Nothing is pushed or merged. They await the owner's approval.

## 2026-12-13, status update

The "Status", "Not verified" and "Diagrams" lines above are out of date. Checked against main (65343a5):

- The three cycle-1 branches are merged: README quick start (5719895), sample-output test (860ae0d) and the ledger seed checks (d35569f).
- The diagrams are on main in docs/diagrams/ (25eec2f) and linked from the README; there is no docs/diagrams branch on GitHub.
- Backlog items 1, 2 and 4 are done (pull requests #3, #4). Items 3 and 5 (docs part) are done in pull request #7: the CI arrows in architecture.md and the ledger quantity line in the README. A trigger for item 5 is not written.
- CI runs on Linux on every push: ruff, mypy, seed.py, every query and the tests. `run.ps1` is still not run under PowerShell.
- 8 tests pass on main.
