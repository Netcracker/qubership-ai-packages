# Checks

## Round 1 — target: working tree = HEAD 44991dc (base 5c64077)

- `python3 -m pytest -q` → exit 0, 9 passed in 0.02s.
- Build: none (pure Python library, no build step).
- Diff coverage: not reported by this project's tooling; skipped.
- Formatter/linter: none configured in pyproject.toml; skipped.
- Pre-existing failures: none.

## Round 1 fixes — target: working tree after F-001..F-005 (pre-round-2)

- Removed untracked `src/textkit/__pycache__/`, `tests/__pycache__/`, `.pytest_cache` (F-006); tests now run with `PYTHONDONTWRITEBYTECODE=1 ... -p no:cacheprovider` so no artifacts land in the tree.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 22 passed.
- `teeth.py --dir <review_dir>/teeth --all` → baseline green; F-001, F-002, F-004 all `teeth` (reverts fail the named tests).
- Mutation testing / diff coverage: no tool in this project; skipped. Branch reach shown by construction: table cases include partial last pages (11/5, 3/5, 14/4) and exact multiples (10/5, 5/1, 1/1); rejection table hits `number < 1` (0, -1) and `> page_count` (10/3, 11/4, 0/1).
- Formatter: none configured; skipped.

## Round 2 — target: working tree with round-1 fixes (see rounds/2/target.json)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 22 passed. Inputs unchanged since the round-1 fix check.
- No untracked files in the tree (`git status --short --untracked-files=all` shows only the two modified files).

## Round 2 fixes — target: working tree after F-007 (pre-round-3)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 25 passed.
- `teeth.py --all` → baseline green; F-001, F-002, F-004, F-007 all `teeth`.
- Mutation testing / diff coverage / formatter: none in this project; skipped.

## Round 3 — target: working tree with round-2 fixes (see rounds/3/target.json)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 25 passed (inputs unchanged since the round-2 fix check).

## Handoff — final target: working tree = round-3 snapshot 76ccea8 (no edits since)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 25 passed.
- `teeth.py --all` after the loop stopped → baseline green; F-001, F-002, F-004, F-007 all `teeth`.
- Skipped: build (none), diff coverage and mutation testing (no tool in this project), formatter (none configured).
- Pre-existing failures: none.
- §6a: no deferred prose items; the only comment the fixes touched (`page_range` docstring) was reviewed in rounds 2 and 3. Skipped.

## Round 4 — target: working tree after final-review findings (see rounds/4/target.json)

Changes since round 3 (final-review §6b, substantive): `page_range` docstring lists every ValueError condition (negative total, per_page < 1, number outside 1..page_count) and says "no items" instead of "an empty list"; removed `test_page_range_rejects_page_past_the_end` (duplicate of `rejects_page_out_of_range[10-3-5]`); the every-page table test is parametrized per page (`EVERY_PAGE`, 16 cases) with `test_every_page_table_reaches_full_and_partial_pages` asserting 16 cases, 3 of them partial last pages.

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 35 passed.
- `teeth.py --all` (F-001/F-002 expectations updated to the new per-page ids) → baseline green; F-001, F-002, F-004, F-007 all `teeth`.
- Skipped: build, diff coverage, mutation testing, formatter (none in this project).

## Handoff — final target: working tree = round-4 snapshot b556d83 (no edits since)

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` → exit 0, 35 passed.
- `teeth.py --all` after the loop stopped → baseline green; F-001, F-002, F-004, F-007 all `teeth`.
- Skipped: build, diff coverage, mutation testing, formatter (none in this project). Pre-existing failures: none.
- §6a: no deferred prose items; the docstring edit was reviewed in round 4. Skipped.
