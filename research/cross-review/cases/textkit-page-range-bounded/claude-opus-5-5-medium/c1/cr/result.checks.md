# Checks

## Round 1 — target snapshot 10269fad5628d36c01e484ff974e565616dfd1ce (tree 70c16037), head 44991dc

- `python3 -m pytest -q` (repo root): exit 0, 9 passed in 0.03s. Run on the working tree, which matches the snapshot (clean checkout of 44991dc).
- Build: none (pure Python library, no build step).
- Formatter/linter: none configured in pyproject.toml; skipped.
- Diff coverage / mutation testing: the build reports neither; skipped.
- Pre-existing failures: none.

## Round 1 fixes — working tree after F-001..F-004 (not yet snapshotted; max-rounds 1 leaves no round to review it)

- `python3 -m pytest -q`: exit 0, 19 passed in 0.06s.
- `teeth.py --dir <run>/teeth --all`: baseline green; F-001 teeth (3 new failures), F-002 teeth (6), F-004 teeth (2). Fresh junit XML per run, exit status read by the script.
- Formatter/linter: none configured; skipped.
- Diff coverage / mutation testing: not available in this build; the reverts above stand in for the mutation run.
- Pre-existing failures: none.

## Handoff — final working tree (round 1 fixes + §6a/§6b docstring wording), not reviewed by any round

- `python3 -m pytest -q`: exit 0, 19 passed in 0.02s.
- `teeth.py --dir <run>/teeth --all`: baseline green; F-001, F-002, F-004, F-004-upper (new, from the final review: upper bound loosened by one page) all `teeth`.
- Formatter/linter: none configured; skipped. Diff coverage / mutation testing: not available; skipped.
- Pre-existing failures: none.
- Status: required checks pass. The run's verdict is still `incomplete`: the fixes landed after the round-1 snapshot and max-rounds 1 left no round to review them.
