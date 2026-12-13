# Checks

## Round 1 — target: working tree at HEAD 44991dc (no edits)

- `python3 -m pytest -q` — exit 0, 9 passed. No build step (pure Python). No diff-coverage or mutation tool configured in the repository; none run.
- Pre-existing failures: none.

## Round 1 fixes (§5b)
- `teeth.py --dir teeth --all` — baseline green; F-001, F-002, F-003 each: teeth (named tests newly failing on revert/mutant).
- Formatter: none configured in pyproject.toml; none run.
- Mutation / diff coverage: no tool configured; the teeth reverts stand in.

## Round 2 — target: working tree (HEAD 44991dc + round-1 fixes)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 20 passed in 0.02s.
- Untracked `__pycache__` / `.pytest_cache` removed before the snapshot (repository has no .gitignore; build output, not part of the change).

## Round 2 fixes (§5b)
- `teeth.py --only F-004` — baseline green; F-004: teeth (all three new cases fail on the inline-arithmetic mutant).

## Round 3 — target: working tree (HEAD 44991dc + round-1 and round-2 fixes)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed in 0.02s.

## Handoff (§6) — target: final working tree, identical to round-3 snapshot 187ceaa
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed in 0.02s.
- `teeth.py --dir teeth --all` after the loop stopped — baseline green; F-001..F-004 all: teeth.
- Formatter, mutation, diff coverage: none configured in the repository; not run.
- Required checks: all passed. No pre-existing failures.

## Round 4 — target: working tree after §6b final-review edits (docstring wording; cross-check test collects all mismatches)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed in 0.03s.
- `teeth.py --dir teeth --all` on this tree — baseline green; F-001..F-004 all: teeth.
- Round 4 marked stale: Codex ran pytest in the live tree and wrote untracked `__pycache__/*.pyc`, changing its end digest. Tracked sources were unchanged (`git diff --stat <r4 snapshot>` empty). The .pyc files were removed.

## Round 5 — target: same tree as round 4 (re-review because round 4 was stale)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed in 0.02s. Codex launched with PYTHONDONTWRITEBYTECODE=1 and PYTEST_ADDOPTS='-p no:cacheprovider'.

## Handoff (§6), second pass — target: final working tree, identical to round-5 snapshot 3f51efe
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 23 passed in 0.03s.
- `teeth.py --dir teeth --all` — baseline green; F-001..F-004 all: teeth.
- Formatter, mutation, diff coverage: none configured; not run.
- Required checks: all passed. No pre-existing failures.
