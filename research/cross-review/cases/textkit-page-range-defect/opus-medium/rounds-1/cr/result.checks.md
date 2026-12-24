# Checks

## Round 1 — target dd8b6bfcfa8177a1471e5735126484a567743883

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (whole suite): exit 0, 9 passed.
- Build: skipped, pyproject.toml declares no build backend and the tests import from `src`.
- Lint, format, coverage: skipped, the repository configures none.
- Failures that predate the change: none.

## Round 2 — target 8b711d0c8751b644fbefe2ff7974fcd7e413c357

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (whole suite): exit 0, 14 passed.
- `teeth.py --all` (5 reverts): baseline green, each named test fails on its revert.
- Build, lint, format, coverage, mutation tool: skipped, the repository configures none.
- Failures that predate the change: none.

## Round 3 — target 1702c05d20de62a8ea2eba6b17a7e1b33815793e

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (whole suite): exit 0, 18 passed.
- `teeth.py --all` (9 reverts): baseline green, each named test fails on its revert.
- Build, lint, format, coverage, mutation tool: skipped, the repository configures none.
- Failures that predate the change: none.

## Handoff — same tree as round 3, no edit after the snapshot

- Whole suite rerun after the loop: exit 0, 18 passed.
- `teeth.py --all` rerun after the loop (9 reverts): exit 0, each named test fails on its revert.

## Round 4 — target c9c0fb3bb7965cbde9edd075ea0c5466b348f251

The final review found no test with one item per page, the smallest accepted size; test_page_range_one_item_per_page was
added after the loop had stopped, which opened this round.

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (whole suite): exit 0, 19 passed.
- `teeth.py --all` (10 reverts): baseline green, each named test fails on its revert.
- Build, lint, format, coverage, mutation tool: skipped, the repository configures none.
- Failures that predate the change: none.

## Final handoff — same tree as round 4, no edit after the snapshot

- Whole suite rerun after the loop: exit 0, 19 passed.
- All 10 reverts rerun after the loop, in three concurrent `teeth.py` calls: exit 0 each, each named test fails on its revert.
- `final-review`, second pass on this tree: no substantive or taste findings (`final-review-2.md` in the run directory).
