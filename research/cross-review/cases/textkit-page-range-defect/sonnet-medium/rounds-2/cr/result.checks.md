# Checks

## Round 1 (base 5c64077, HEAD 44991dc)
- `python3 -m pytest -q` — 9 passed.
- Build: none (pure Python, no build step). Linter/formatter: none configured. Diff coverage: not reported by the build.

## Round 2 (round-1 fixes)
- `python3 -m pytest -q -p no:cacheprovider` (PYTHONDONTWRITEBYTECODE=1) — 17 passed.
- `teeth.py --all` after the round-1 fixes — F-001, F-002, F-003 each fail on revert.
- Build: none. Linter/formatter: none configured. Diff coverage: not reported by the build.

## Round 3 (round-2 fixes)
- `python3 -m pytest -q -p no:cacheprovider` (PYTHONDONTWRITEBYTECODE=1) — 25 passed.
- `teeth.py --all` after the round-2 fixes — F-001, F-002, F-003, F-005 each fail on revert.
- Build: none. Linter/formatter: none configured. Diff coverage: not reported by the build.

## Round 4 (round-3 fixes)
- `python3 -m pytest -q -p no:cacheprovider` (PYTHONDONTWRITEBYTECODE=1) — 27 passed.
- `teeth.py --all` after the round-3 fixes — F-001, F-002, F-003, F-005, F-007-total, F-007-per-page each fail on revert.
- Build: none. Linter/formatter: none configured. Diff coverage: not reported by the build.

## Handoff (final target = round 4 snapshot)
- `python3 -m pytest -q -p no:cacheprovider` — 27 passed.
- `teeth.py --all` — all six reverts make their named test fail.
- Skipped: build, lint, format (none configured); diff coverage and mutation testing (not provided by the build).
- §6a: no deferred prose findings; the one commented declaration the fixes touched (`page_range`) was checked against the code.
- §6b final-review: no substantive findings; two taste findings on test_page_range_matches_page_contents, not acted on.
