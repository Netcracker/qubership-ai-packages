# Checks

## Round 1 (target: HEAD 5c64077)
- `python3 -m pytest -q`: 7 passed (exit 0)
- Build/formatter/diff coverage: none configured; skipped.
- Pre-existing failures: none.

## Round 2 (target: HEAD 5c64077 + working-tree test additions; added after final-review finding on item 3)
- `python3 -m pytest -q`: 11 passed (exit 0)
- Teeth (manual revert, source restored afterwards): base formula `total // per_page` -> 4 failed (partial_last_page, rounds_up [1-5-1], [14-5-3], [7-3-3]); mutant `(total + 4) // per_page` -> 1 failed (rounds_up [5-1-5]).
- Build/formatter/diff coverage: none configured; skipped.

## Handoff (final target = round 2 tree)
- `python3 -m pytest -q`: 11 passed (exit 0) after final-review pass 2; no source change since round 2 snapshot.
