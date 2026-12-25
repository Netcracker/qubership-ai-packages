# Checks

## Round 1, HEAD 44991dc
- `python3 -m pytest -q`: 9 passed.
- Build, linter, diff coverage: skipped, the project configures none.

## Round 2, working tree snapshot (see rounds/2/target.json)
- `python3 -m pytest -q`: 90 passed.
- `teeth.py --all`: F-001, F-002, F-003 have teeth.
- Build, linter, formatter, diff coverage, mutation testing: skipped, the project configures none.

## Handoff, after the docstring edit of §6a
- `python3 -m pytest -q`: 90 passed.

## Round 3, after the final-review test (see rounds/3/target.json)
- `python3 -m pytest -q`: 92 passed.
- `teeth.py --all`: F-001, F-002, F-003, FR-1 have teeth.
