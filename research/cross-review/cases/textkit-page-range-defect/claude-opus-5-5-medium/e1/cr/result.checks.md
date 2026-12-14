# Checks

## Round 1 — target: working tree = HEAD 44991dc (base 5c64077)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 9 passed.
- Build: none (pure-Python package, no build step). Skipped.
- Formatter/linter: the repository configures none. Skipped.
- Diff coverage / mutation testing: the repository configures neither. Skipped.
- Pre-existing failures: none.

## Round 2 — target: working tree = HEAD 44991dc + round-1 fixes (F-001..F-003)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 19 passed.
- `teeth.py --dir <run>/teeth --all` — baseline green; F-001, F-002 (4 reverts), F-003 all `teeth`.
- Build, formatter, diff coverage, mutation testing: none configured. Skipped.
- Pre-existing failures: none.

## Handoff — final target: working tree = round-2 snapshot (unchanged since)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 19 passed.
- `teeth.py --all` after the loop stopped — baseline green; all six reverts `teeth`.
- Build, formatter, diff coverage, mutation testing: none configured. Skipped.
- All required checks pass.

## Round 3 — target: round-2 tree + final-review (§6b) fixes: page_range validates total/per_page before the page
## check, docstring lists every ValueError, tests get named ids and a table for invalid total/per_page

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed.
- `teeth.py --all` — baseline green; 8 reverts (F-001, four F-002, F-003, FR-1-inline-count, FR-1-check-order) all `teeth`.
- Build, formatter, diff coverage, mutation testing: none configured. Skipped.
- Pre-existing failures: none.

## Handoff — final target: working tree = round-3 snapshot (unchanged since)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed.
- `teeth.py --all` after the loop stopped — baseline green; all 8 reverts `teeth`.
- final-review re-run (§6b): no substantive findings; one taste finding (test ids) not acted on.
- Build, formatter, diff coverage, mutation testing: none configured. Skipped.
- All required checks pass.
