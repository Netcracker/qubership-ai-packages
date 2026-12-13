# Checks

## Round 1 — target: HEAD 44991dc (clean tree), base 5c64077

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` | exit 0, 9 passed |

Skipped: build (pure-Python library, no build step); diff coverage and mutation testing (the project configures neither tool); formatter (none configured in pyproject.toml).
Pre-existing failures: none.

## Round 1 fixes — target: working tree after F-001..F-004 (before round 2 snapshot)

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` | exit 0, 19 passed |
| `teeth.py --dir <run>/teeth --all` | baseline green; F-001, F-002, F-004, F-004-upper: teeth (each revert makes its named tests fail) |

Skipped: formatter (none configured); mutation/diff coverage (no tool configured; the teeth reverts stand in for the single-mutation cases).

## Round 2 — target: working tree with round-1 fixes (untracked __pycache__ removed before snapshot)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 19 passed |

Skipped: build, formatter, diff coverage/mutation (none configured).

## Round 2 fixes — target: working tree after F-007 (test only)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 22 passed |
| `teeth.py --dir <run>/teeth --all` | baseline green; F-001, F-002, F-004, F-004-upper, F-007: teeth |

## Round 3 — target: same tree as "Round 2 fixes" (inputs unchanged; that result counts)

## Handoff — target: round 3 snapshot + §6a prose edits (page_range docstring, README Usage)

| Command | Result |
| --- | --- |
| `teeth.py --dir <run>/teeth --all` (on round 3 tree, after loop stop) | baseline green; F-001, F-002, F-004, F-004-upper, F-007: teeth |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (after prose edits) | exit 0, 22 passed |
| README example probe `page_range(11, 2, 5)` | `(6, 10)` |

All required checks pass. Pre-existing failures: none.

## Handoff (repeat) — target: after final-review docstring rewording

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` | exit 0, 22 passed |

All required checks pass. The change since the round 3 snapshot is prose only (page_range docstring, README Usage).
