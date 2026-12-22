# Checks

## Round 1 (HEAD 44991dc)
- `python3 -m pytest -q`: 9 passed. Build: none (pure Python). Coverage: not reported.

## Round 2 (HEAD 44991dc + uncommitted fixes)
- `python3 -m pytest -q`: 16 passed. Teeth (`teeth.py --all`): F-001, F-002, F-004 all show teeth; baseline green. No build/coverage/formatter configured.

## Round 3 (HEAD 44991dc + uncommitted fixes)
- `python3 -m pytest -q`: 20 passed. `teeth.py --all`: F-001, F-002, F-004, F-005, F-006 all show teeth. No build/coverage/formatter configured.

## Handoff (final target = round 3 snapshot)
- `python3 -m pytest -q`: 20 passed. No code changed after round 3; final-review found taste items only (not acted on). Pre-existing: untracked __pycache__ not ignored.
