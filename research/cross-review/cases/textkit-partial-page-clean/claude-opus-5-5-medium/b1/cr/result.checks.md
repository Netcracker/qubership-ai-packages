# Checks

## Round 1 — target snapshot 364896178c46012a4db8d17b4a19c283b8e53a86 (head 5c64077, clean tree)

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` (repo root) | exit 0, 7 passed |

Skipped: build (pure-Python package, no build step); diff coverage and mutation testing (the project configures neither).
Pre-existing failures: none.

## Handoff — final target = HEAD 5c64077 (tracked tree unchanged since the round-1 snapshot; no fixes applied)

| Command | Result |
| --- | --- |
| `python3 -m pytest -q` (repo root) | exit 0, 7 passed |
| base `page_count(11, 5)` (669de41 paginate.py) | returns 2, so `test_page_count_counts_partial_last_page` is red on the base commit |

Skipped: teeth.py (no fix this run, so `teeth/` holds no reverts); mutation testing and diff coverage (not configured).
All required checks pass.

## Round 2 — after the §6b final-review finding (two tests added to tests/test_paginate.py)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (repo root) | exit 0, 9 passed |
| The same suite run against base 669de41 `src/` (git archive into the scratchpad) | 3 failed (`counts_partial_last_page`, `counts_nearly_full_last_page`, `fewer_items_than_one_page`), 6 passed: each new test is red on the base |

The untracked `__pycache__/` that the round-1 test run left behind was deleted before this snapshot. Later runs do not write bytecode.
Skipped: mutation testing and diff coverage (not configured).

## Round 3 — after the second §6b final-review finding (per_page varied: two tests added)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (repo root) | exit 0, 11 passed |
| The suite against base 669de41 `paginate.py` (scratchpad copy) | 4 failed (`counts_partial_last_page`, `counts_nearly_full_last_page`, `fewer_items_than_one_page`, `counts_partial_last_page_of_another_size`), 7 passed. `one_item_per_page` passes on the base by design: no partial page exists at per_page=1 |
| The suite against the mutant `return (total + 4) // per_page` (scratchpad copy) | 2 failed (`one_item_per_page`: 7 != 3; `counts_partial_last_page_of_another_size`), 9 passed. The mutant that survived round 2 is now killed |

Skipped: mutation tooling and diff coverage (not configured; the mutant above was made by hand because the reviewer named it).

## Round 4 — after the third §6b final-review finding (test renamed: `..._of_another_size` → `..._with_three_per_page`)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (repo root) | exit 0, 11 passed |

The rename changes no assertion. The round-3 red runs (base) and the mutant kill still apply to the same body.

## Handoff — final target = the round-4 snapshot (working tree unchanged since)

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider` (repo root) | exit 0, 11 passed |
| final-review (§6b) after round 4 | no findings |

teeth.py: not run, because `teeth/` holds no reverts. The regression evidence is the base red runs and the hand-made mutant recorded in round 3.
All required checks pass.
