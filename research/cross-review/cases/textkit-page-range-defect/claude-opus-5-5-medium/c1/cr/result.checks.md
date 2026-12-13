# Checks

## Round 1 — target: working tree at HEAD 44991dc (clean), snapshot per rounds/1/target.json

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` (repo root) | exit 0, 9 passed |

No build step (pure Python). Diff coverage: not reported by this build (no coverage tool configured). No pre-existing failures.

## Round 1 fixes (§5b) — target: working tree after F-001..F-003 fixes

| Command | Result |
| --- | --- |
| `python3 -m pytest -q -p no:cacheprovider` | exit 0, 18 passed |
| `teeth.py --dir teeth --all` (baseline + 3 reverts, JUnit XML) | baseline green; F-001, F-002, F-003: teeth |

Skipped: mutation testing and diff coverage (the project configures no coverage or mutation tool); formatter (none configured).

## Round 2 — target: rounds/2/target.json (round 1 fixes; untracked __pycache__ removed)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 18 passed |

Inputs unchanged since the round 1 teeth run (F-001..F-003 teeth still apply).

## Round 2 fixes (§5b) — target: working tree after F-006 tests

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 20 passed |
| `teeth.py --dir teeth --only F-006` | baseline green; F-006: teeth |

Skipped: mutation testing, diff coverage, formatter (none configured).

## Round 3 — target: rounds/3/target.json (round 2 fixes)

Inputs unchanged since the round 2 fix checks: pytest 20 passed; teeth F-006 green.

## After round 3 stop — teeth.py --all

`teeth.py --dir teeth --all`: baseline green; F-001, F-002, F-003, F-006: teeth.

## Round 4 — target: rounds/4/target.json (§6a: page_range docstring names every ValueError; README Usage lists page_range — closes deferred F-005)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 20 passed |
| README example checked by running `page_range(11, 3, 5)` | `(11, 11)`, matches the comment |

## Handoff check — final target = round 4 snapshot (working tree unchanged since)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 20 passed |
| `teeth.py --dir teeth --all` | baseline green; F-001, F-002, F-003, F-006: teeth |

All required checks pass. Not available in this project: coverage, mutation testing, formatter, linter.
