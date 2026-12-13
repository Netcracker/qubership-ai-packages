# Checks

## Round 1 — target: working tree at HEAD 44991dc (snapshot in rounds/1/target.json)

- `python3 -m pytest -q` — exit 0, 9 passed. No build step (pure Python). Diff coverage: not reported by this project (no coverage tool configured).
- No linter/formatter configured in pyproject.toml; skipped.
- Pre-existing failures: none.
- Note: the round 1 snapshot included untracked `__pycache__/*.pyc` written by the pre-snapshot pytest run (no `.gitignore`); not part of the change. Removed before the round 1 fixes.

## Round 1 fixes — target: working tree after F-001..F-003 (pre-round-2)

- `python3 -m pytest -q` — exit 0, 19 passed.
- `teeth.py --dir teeth --all` — baseline green; F-001, F-002, F-003, F-003-upper: teeth (each revert newly fails its expected tests).
- Formatter/linter: none configured in the repository (pyproject.toml has only pytest settings); skipped.
- Mutation testing / diff coverage: not configured; skipped. Hand reverts in `teeth/` stand in.

## Round 2 — target: rounds/2/target.json (working tree with round 1 fixes)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 19 passed (inputs identical to the round 1 fixes record; run without writing bytecode so the snapshot stays clean).
- Formatter/linter, coverage, mutation: not configured; skipped.

## Round 2 fixes — target: working tree after F-005 (pre-round-3)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 22 passed.
- `teeth.py --dir teeth --only F-005` — baseline green; F-005: teeth.
- Formatter/linter, coverage, mutation: not configured; skipped.

## Round 3 — target: rounds/3/target.json (working tree with round 2 fixes)

- Tests: the "Round 2 fixes" record above (22 passed) has identical inputs; it counts for this target.
- Formatter/linter, coverage, mutation: not configured; skipped.

## Handoff (after §6a docstring edit) — target: final working tree

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 22 passed.
- `teeth.py --dir teeth --all` (run after the loop stopped, before the docstring edit; the edit touches only the docstring) — baseline green; F-001, F-002, F-003, F-003-upper, F-005: all teeth.
- Formatter/linter, coverage, mutation: not configured; skipped.
- Pre-existing: none failing. All required checks pass.

## Handoff (after §6b prose fix: raises sentence split in two) — target: final working tree

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 22 passed.
- No code or test changed since the teeth run; docstring only.
