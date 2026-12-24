# Checks

## Round 1

- `python3 -m pytest -q` (repository root): 7 passed, exit 0.
- Build, lint, diff coverage: skipped, the project configures none.

## Round 2 (two tests added for the final-review finding)

- `python3 -m pytest -q -p no:cacheprovider` (PYTHONDONTWRITEBYTECODE=1): 9 passed, exit 0.
- `teeth.py --all`: see the run output; reverts `one-short` and `one-per-page`.
- Build, lint, diff coverage, mutation testing: skipped, the project configures none.

## Handoff (final tree, same as the round 2 snapshot 6b0b89a6)

- `python3 -m pytest -q -p no:cacheprovider` (PYTHONDONTWRITEBYTECODE=1):

```
.........                                                                [100%]
9 passed in 0.02s
exit=0
```

- `teeth.py --dir <run>/teeth --all`:

```
baseline: running the suite with every fix in place
baseline: green
one-per-page: teeth — newly failing: tests.test_paginate.test_page_count_one_item_per_page
one-short: teeth — newly failing: tests.test_paginate.test_page_count_counts_last_page_one_item_short

summary:
  teeth     one-per-page
  teeth     one-short
exit=0
```

- Second `final-review`, on the final tree: no findings.
