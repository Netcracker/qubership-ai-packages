# Checks
## Round 1, target: HEAD 44991dc (clean tree)
- `python3 -m pytest -q`: 9 passed. No build step. Diff coverage not reported. No failures predating the change.
## Round 1 fixes, target: working tree after fixes (uncommitted)
- `python3 -m pytest -q`: 19 passed.
- `teeth.py --all`: baseline green; F-001..F-004 all show teeth.
- No formatter configured; no mutation tool or diff coverage available (skipped).
- Stray untracked __pycache__ from earlier test runs were captured in the round-1 snapshot; removed afterwards.
