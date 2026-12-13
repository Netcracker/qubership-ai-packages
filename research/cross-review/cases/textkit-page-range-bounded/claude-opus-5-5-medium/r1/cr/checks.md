# Checks

## Round 1 — target: working tree at HEAD 44991dc (snapshot in rounds/1/target.json)

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` | exit 0, 9 passed |

- Skipped: diff coverage — the project configures no coverage tool and `pytest-cov` is not installed.
- Skipped: mutation testing — the project configures none.
- No build step (pure-Python package); no formatter or linter configured in `pyproject.toml`.
- Pre-existing failures: none.

## Round 1 fixes — target: working tree after the F-001..F-003 fixes (after snapshot r1, before any later snapshot)

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` | exit 0, 19 passed |
| `teeth.py --dir <review_dir>/teeth --all` (pytest with `--junitxml`, fresh report per run) | baseline green; F-001, F-002, F-003-lower, F-003-upper all `teeth` |

- Skipped: diff coverage and mutation testing — none configured, `pytest-cov` not installed; the reverts above stand in for the fixes.
- Skipped: formatter — none configured in the repository.

## Handoff — target: final working tree (HEAD 44991dc + uncommitted round-1 fixes; not covered by a review round)

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` | exit 0, 19 passed |
| `teeth.py --all` after the loop stopped | all four reverts `teeth` |

All required checks pass. The review verdict is `incomplete` only because max_rounds = 1 left no round to review the fixes.
