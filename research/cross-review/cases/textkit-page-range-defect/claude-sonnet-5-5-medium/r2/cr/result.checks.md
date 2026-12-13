# Checks
## Round 1 — snapshot e9ab3859
- `python3 -m pytest -q` (repo root): 9 passed. No failures predating the change. Diff coverage: not reported by the build (no coverage tool configured). Mutation testing: not available; skipped.
- After round-1 fixes: `python3 -m pytest -q`: 17 passed. teeth.py --all: baseline green; F-001 and F-004 revert each newly fail the named tests.
## Round 2: pytest 17 passed (same tree as above, pycache removed)
- Round 2 fixes: pytest 19 passed; teeth F-001/F-004/F-006 checked.
## Round 3: pytest 19 passed
- After 6a docstring edit: pytest 19 passed; teeth --all F-001,F-004,F-006 all have teeth.
