# Checks
## Round 1 — snapshot 866c0c7af6f4 (HEAD 5c64077, clean tree)
- `python3 -m pytest -q` (repo root): 7 passed. Pre-existing failures: none.
- Build/formatter/diff coverage/mutation tooling: none configured in the repo (skipped).
## Final (handoff) — tree unchanged since round 1 snapshot 866c0c7
- `python3 -m pytest -q`: 7 passed. No fixes were made, so no teeth/mutation runs apply (no teeth directory); no formatter configured.
## Round 2 — tree = HEAD 5c64077 + two added tests (final-review boundaries)
- `python3 -m pytest -q`: 9 passed.
- Tooth (manual revert of `(total + per_page - 1) // per_page` to `total // per_page`): 3 failed (partial_last_page, fewer_items_than_one_page, largest_remainder), 6 passed; revert undone, 9 passed after.
## Final (handoff) — tree = round 2 snapshot cd039df
- `python3 -m pytest -q`: 9 passed. Tooth for the added tests: see Round 2 (revert to `total // per_page` fails 3 tests). No formatter/coverage/mutation tooling configured.
