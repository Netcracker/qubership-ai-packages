# Checks

## Round 1 — target: working tree at HEAD 5c64077 (base 669de41)
- `python3 -m pytest -q` — exit 0, 7 passed.
- Skipped: build (pure-Python package, nothing to compile); diff coverage / mutation testing (the build has neither configured); formatter (the project configures none).
- Red on base: tests at HEAD with `src/textkit/paginate.py` from 669de41, in a scratch copy — `test_page_count_counts_partial_last_page` fails (`assert 2 == 3`), 6 others pass. The regression test catches the reported bug.
- No failures that predate the change.

## Round 2 — target: working tree (HEAD 5c64077 + test-only edit to tests/test_paginate.py answering the §6b final-review finding)
- Removed the untracked `__pycache__` dirs (generated, not part of the change) before the snapshot.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 10 passed.
- `teeth.py --dir <run>/teeth --all` — baseline green; revert `ceil-division` (restore paginate.py from 669de41): teeth, newly failing `test_page_count_counts_partial_last_page`, `test_page_count_rounds_remainder_up[single-item-below-one-page]`, `test_page_count_rounds_remainder_up[largest-remainder]`. `[one-item-per-page]` passes on base too, as expected (boundary control: floor and ceil agree when per_page is 1).
- Skipped: build, coverage, mutation, formatter — none configured.

## Handoff — final target = round 2 snapshot (tree unchanged since)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` — exit 0, 10 passed.
- `teeth.py --all` after the loop stopped — `ceil-division`: teeth (same three tests newly failing on the base code).
- final-review (§6b), run twice: run 1 had one substantive finding (missing boundary cases), fixed in round 2; run 2 had no substantive findings and one taste note (fold the 11/5 test into the parametrized table), not acted on.
- Required checks: all pass. Ready.
