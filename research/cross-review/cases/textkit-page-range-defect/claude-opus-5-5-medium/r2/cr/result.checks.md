# Checks

## Round 1 — target snapshot 84470951f21ffcf0500140736fa0a62569831dc6 (head 44991dc)
- `python3 -m pytest -q` (repo root): exit 0, 9 passed.
- Build: none (pure-Python library, no build step).
- Diff coverage / mutation testing: not available in this repository (no coverage or mutation tool configured); skipped.
- Pre-existing failures: none.

## Round 2 — target snapshot (rounds/2/target.json), working tree with round-1 fixes
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 20 passed.
- `teeth.py --all` (round 1 fixes): baseline green; F-001, F-002-lower, F-002-offset all show teeth.
- Formatter: none configured in pyproject.toml; skipped.
- Coverage / mutation tooling: not configured; skipped (branch reach asserted by the grid test's counter).

## Handoff — final tree (round-2 snapshot d16b38c + §6a docstring edit for F-004)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 20 passed.
- `teeth.py --all` after the loop stopped: baseline green; F-001, F-002-lower, F-002-offset all teeth.
- Formatter / coverage / mutation: none configured; skipped.
- Pre-existing failures: none.

## Round 3 — target snapshot (rounds/3/target.json): §6a docstring edit (F-004) + final-review fixes (docstring lists page_count's errors; tests for per_page 0 and total -1)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 22 passed.
- `teeth.py --all`: baseline green; F-001, F-002-lower, F-002-offset, FR-upper (past-the-end guard removed), FR-validate (page_count call inlined, no validation) all teeth.
- Formatter / coverage / mutation: none configured; skipped.

## Handoff — final tree (round-3 snapshot a885f59 + §6b wording-only docstring rewrite of page_range's raise sentence)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 22 passed.
- `teeth.py --all` (after the loop stopped and after the rewrite): baseline green; F-001, F-002-lower, F-002-offset, FR-upper, FR-validate all teeth.
- Formatter / coverage / mutation: none configured; skipped.
- Pre-existing failures: none. All required checks pass.
- Final review (§6b): pass 1 (final-review-1.md) 3 substantive, acted on via round 3; pass 2 (final-review-2.md) 1 substantive wording item, fixed directly as prose (same contract, clearer sentence); taste items 3a.1/5.1/5.2 not acted on.
