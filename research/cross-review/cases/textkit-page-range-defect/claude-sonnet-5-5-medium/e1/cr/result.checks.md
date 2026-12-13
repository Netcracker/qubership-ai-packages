# Checks

## Round 1 — HEAD 44991dc
- `python3 -m pytest -q` → 9 passed (exit 0).
- No build, formatter, coverage or mutation tooling configured; skipped.
- Round 1 (fixed in tree, after fixes): `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q` → 16 passed. Teeth by hand: 3 reverts each fail the expected tests (see rounds/1/fix-plan.md).

## Round 2 — tree with round-1 fixes
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → 16 passed (exit 0).
- No build, formatter, coverage or mutation tooling configured; skipped.

## Handoff — final tree (round-2 snapshot plus a wording-only docstring edit, §6a)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → 16 passed (exit 0).
- final-review: no substantive findings; 3 taste findings recorded, not acted on.
- Skipped: build, formatter, coverage, mutation tooling (none configured). teeth.py not used; reverts were run by hand in round 1.
