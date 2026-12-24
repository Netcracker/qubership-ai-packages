# Checks

## Round 1 (target: HEAD 44991dc, clean tree)
- `python3 -m pytest -q` (with PYTHONDONTWRITEBYTECODE=1, so no `__pycache__` joins the target): 9 passed.
- Build, linter, formatter, diff coverage, mutation testing: skipped; `pyproject.toml` configures none.
- Failures that predate the change: none.
- After the round 1 fixes: `python3 -m pytest -q`: 17 passed. `teeth.py --all`: baseline green, all 4 reverts fail their named tests.

## Round 2 (target: HEAD 44991dc plus the round 1 fixes)
- `python3 -m pytest -q`: 17 passed.
- Build, linter, formatter, diff coverage, mutation testing: skipped; `pyproject.toml` configures none.
- Failures that predate the change: none.

## Handoff (final target: the round 2 snapshot, unchanged since)
- `python3 -m pytest -q`: 17 passed.
- `teeth.py --all`: baseline green, all 4 reverts fail their named tests.

## Round 3 (target: round 2 plus two tests the final review asked for)
- Change: `test_page_range_one_item_per_page` and `test_page_range_single_item`, for the smallest accepted `per_page` and `total`.
- `python3 -m pytest -q`: 19 passed.
- `teeth.py --all`: baseline green, all 7 reverts fail their named tests.
- Build, linter, formatter, diff coverage, mutation testing: skipped; `pyproject.toml` configures none.
- Failures that predate the change: none.

## Handoff, final (target: the round 3 snapshot, unchanged since)
- `python3 -m pytest -q`: 19 passed.
- `teeth.py --all`: baseline green, all 7 reverts fail their named tests.
