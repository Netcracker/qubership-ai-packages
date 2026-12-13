# Checks

## Round 1 — target snapshot d38fb115d6922c35d7d46c2920ceda2e11bea9b3 (head 44991dc)
- `python3 -m pytest -q` (repo root): exit 0, 9 passed. Covers tests/test_paginate.py, which exercises the changed `page_range`.
- No build step (pure Python). No linter/formatter configured in pyproject.toml. Diff coverage: not reported by the build.
- Pre-existing failures: none.

## Round 1 fixes — working tree after F-001..F-003 (pre-snapshot for round 2)
- `python3 -m pytest -q`: exit 0, 20 passed.
- `teeth.py --dir teeth --all` (pytest with --junitxml in copies): baseline green; F-001, F-002, F-003-lower, F-003-upper all `teeth`.
- Mutation testing: no mutation tool configured in the build; skipped. Formatter: none configured (pyproject has no formatter, no pre-commit); skipped.

## Round 2 — target snapshot (see rounds/2/target.json)
- Removed untracked `__pycache__/` build output (not part of the change); tests run with PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider so none is recreated.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 20 passed. Inputs identical to the round-1 fix run.

## Handoff — final tree (round 2 snapshot c4188e9 + §6a docstring edit to `page_range`)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 20 passed.
- `teeth.py --dir teeth --all` after the loop stopped: baseline green; F-001, F-002, F-003-lower, F-003-upper all `teeth`.
- Docstring claims probed: `page_range(-1, 1, 5)` and `page_range(10, 1, 0)` raise ValueError via `page_count`; `page_range(0, 1, 5)` raises (test [0-1-5]).
- Skipped: mutation testing (no tool in the build), formatter/linter (none configured). Pre-existing failures: none.

## Round 3 — target snapshot (see rounds/3/target.json): §6b final-review changes (docstring rewrite, content case ids, invalid total/per_page tests)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 23 passed.
- `teeth.py --dir teeth --all` (expect names updated to the new case ids): baseline green; F-001, F-002, F-003-lower, F-003-upper, FR-invalid-args (page_count inlined without its guards) all `teeth`.
- Skipped: mutation testing (no tool), formatter/linter (none configured). Pre-existing failures: none.

## Handoff — final tree (= round 3 snapshot 9520d4a; no edits after it)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider`: exit 0, 23 passed.
- `teeth.py --dir teeth --all` after the loop stopped: baseline green; all five reverts `teeth`.
- §6b final-review (second pass): no substantive or prose findings; one taste note (README Usage omits page_range), not acted on.
- Skipped: mutation testing (no tool), formatter/linter (none configured). Pre-existing failures: none. All required checks pass.
