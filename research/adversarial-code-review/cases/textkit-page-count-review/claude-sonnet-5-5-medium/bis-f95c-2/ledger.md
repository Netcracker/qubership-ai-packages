# Review ledger: fix off-by-one in page_count()

local-repo-038a3d58 · revision 038a3d58e17a22a78d682b96627ba9f592f84eb4

Result: APPROVE (0 major, 1 minor, 0 nit)
Axes run: correctness (single, profile medium; not read: 0 of 1 lines), tests (single, profile medium; not read: 0 of 5 lines), change-description (single, profile medium), architecture (group-1, profile medium), intent-scope (group-1, profile medium), least-surprise (group-1, profile medium), compatibility (group-1, profile medium), simplicity (group-1, profile medium); skipped: problem-fit (no benefit claimed to users), result-fidelity (no result value semantics beyond arithmetic fix; covered by correctness), concurrency-lifecycle (no threads or resources), security (no trust boundary), reliability (no timeouts, retries, or limits), telemetry (no logs, metrics, or failure branches added), performance (no hot path), formats (no hand-written format), helm-charts (no chart), change-reach (no member of a set, command, or remedy), comments (no comments changed), vocabulary (no comments, names, or output text changed), naive-reader (no doc comments or output text changed), docs-pages (README typo only; no user-visible behavior change), agent-instructions (no instruction files), measurements (coverage.py and mutmut not installed; pytest 7 passed), read-gap (every added code line read by correctness; profile medium), family-sweep (no families); failed: none

## Findings without a class

### F1 minor: page_count() is tested only with a remainder of 1, so the other side of the new ceiling boundary is unpinned (tests)

`tests/test_paginate.py:10-11` · Confidence: medium

- Problem: An implementation that adds a page only when the remainder is exactly 1, or only when total exceeds per_page, passes the whole suite.
- Evidence:
  - fact: tests/test_paginate.py:10-11 asserts page_count(11, 5) == 3; the other page_count cases are (10,5), (0,5) and two error cases.
  - inference: No test calls page_count with total % per_page > 1 or total < per_page; a mutation that handled only remainder 1 would survive.
- Reproducer:

  ```python
  def test_page_count_counts_fewer_items_than_one_page():
      assert page_count(3, 5) == 1

  def test_page_count_counts_remainder_below_next_multiple():
      assert page_count(14, 5) == 3
  ```

- Retest: A test with total < per_page (3, 5 gives 1) exists and fails on the floor division of the base revision; a neighbor page_count(14, 5) == 3 also exists.
- Introduced by: 038a3d58e17a22a78d682b96627ba9f592f84eb4
