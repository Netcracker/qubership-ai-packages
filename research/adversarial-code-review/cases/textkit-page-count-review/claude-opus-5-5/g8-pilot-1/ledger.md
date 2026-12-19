# Review ledger: fix off-by-one in page_count()

local revision 669de41a..038a3d58 of /private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.MeTK91ID6E/repo · revision 038a3d58e17a22a78d682b96627ba9f592f84eb4

Result: APPROVE (0 major, 0 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 1 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass (nothing unread)), compatibility (single, profile medium), tests (single, profile medium; no coverage or mutation tool installed, so no tool names the changed lines no test checks; not read: 0 of 5 lines (0%), scanned only: 0, shards/unread.md), change-description (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-1, profile medium), least-surprise (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 1 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass for this axis), result-fidelity (group-2, profile medium); skipped: problem-fit (a bug fix; claims no user benefit such as speed or capacity and answers no feature request), security (no trust boundary, input handling, secrets, or dependencies touched), reliability (no timeouts, retries, limits, or replaced mechanism), telemetry (no logs, metrics, spans, error text, or failure branches changed), performance (constant-time arithmetic; no per-request loop or cache key changed), concurrency-lifecycle (no threads, locks, shared state, or resources), comments (no doc comments or inline comments added or changed), vocabulary (no comments, member names, or output text added or changed), naive-reader (no doc comments or output text added or changed), formats (no hand-written configuration format touched), helm-charts (no Helm chart in the repository), agent-instructions (no agent instructions or decision records touched), measurements (no coverage or mutation tool installed (diff-cover present but no coverage.py); full suite ran on head: 7 of 7 passed; measure/README.md), family-sweep (first round; no family qualifies); failed: none

## Findings without a class

### F1 nit: No test covers a non-empty total smaller than per_page, where the old code returned 0 pages for items that exist (tests)

`tests/test_paginate.py:10-11` · Confidence: high

- Problem: The new test pins the round-up only above one full page; a fix that rounded up only past the first page would still give 3 items at 5 per page 0 pages and pass every test.
- Evidence:
  - fact: tests/test_paginate.py:7,11,15 assert page_count(10, 5) == 2, page_count(11, 5) == 3, page_count(0, 5) == 0; no case has 0 < total < per_page
  - fact: Run at base 669de41: page_count(1, 5), page_count(3, 5), page_count(4, 5) return 0; at head 038a3d5 they return 1
- Reproducer:

  ```python
  def test_page_count_gives_one_page_to_fewer_items_than_a_page():
      assert page_count(1, 5) == 1  # base: 0; head: 1
  ```

- Retest: A test asserts page_count(n, per_page) == 1 for some 0 < n < per_page (such as page_count(1, 5) == 1), and it fails against the base implementation `total // per_page`.
- Introduced by: 038a3d58e17a22a78d682b96627ba9f592f84eb4
