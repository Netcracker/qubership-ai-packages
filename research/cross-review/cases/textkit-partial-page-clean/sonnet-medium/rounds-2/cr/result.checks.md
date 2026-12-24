# Checks

## Round 1, snapshot per rounds/1/target.json (HEAD 5c64077)

- `python3 -m pytest -q` (run with -B -p no:cacheprovider): exit 0, `7 passed in 0.02s`
- Build, lint, diff coverage: skipped; the repository configures none.

## Round 2, snapshot per rounds/2/target.json (test for per_page=1 added, uncommitted)

- `python3 -m pytest -q` (run with -B -p no:cacheprovider): exit 0, `8 passed in 0.21s`
- Build, lint, diff coverage: skipped; the repository configures none.
- `teeth.py --all` (revert: `per_page < 1` changed to `per_page <= 1`): exit 0. Two earlier attempts stopped on a malformed config and gave no result.

```
baseline: running the suite with every fix in place
baseline: green
per-page-one: teeth — newly failing: tests.test_paginate.test_page_count_one_item_per_page

summary:
  teeth     per-page-one
```

## Handoff check, final tree

- `python3 -m pytest -q` (run with -B -p no:cacheprovider): exit 0, `8 passed in 0.03s`
- Current tests against the base `paginate.py`, in a scratch copy (expected to fail):

```
FAILED tests/test_paginate.py::test_page_count_counts_partial_last_page - ass...
1 failed, 7 passed in 0.04s
```
