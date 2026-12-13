# Checks
## Round 1, target: HEAD 5c64077
- `python3 -m pytest -q` -> 7 passed. No build step; no diff coverage tool.
- Final target (unchanged since round 1, no code edits after snapshot): `python3 -m pytest -q` -> 7 passed. Teeth: none configured (no fixes made this run). Untracked `__pycache__` dirs come from the test run, not the change.
