# Review ledger: fix off-by-one in page_count()

local:repo@038a3d58 · revision 038a3d58e17a22a78d682b96627ba9f592f84eb4

Result: APPROVE (0 major, 1 minor, 0 nit)
Axes run: intent-scope (group-1, profile medium), docs-pages (group-1, profile medium), compatibility (group-1, profile medium), architecture (group-1, profile medium), least-surprise (group-1, profile medium), correctness (single, profile medium; not read: 0 of 1 lines), tests (single, profile medium; not read: 0 of 5 lines by its coverage file, no coverage tool installed), change-description (single, profile medium), measurements (no coverage tool installed; hand-mutated 7 mutants, tests killed all 6 behaviour-changing ones; see measure/README.md); skipped: problem-fit (no benefit claim to users), result-fidelity (a count is not a reported measurement), concurrency-lifecycle (no shared state), security (no trust boundary change), reliability (no timeouts, retries or limits), telemetry (no logs, metrics or failure branch added), performance (O(1) arithmetic), simplicity (one-line change), formats (no format touched), helm-charts (no chart), change-reach (no member of a set or documented command changed), comments (no comments changed), vocabulary (no comments, names or output text added), naive-reader (no comments or output text added), family-sweep (no families); failed: none

## Findings without a class

### F1 minor: No test varies per_page, so page_count can be wrong for every per_page other than 5 and the suite stays green (tests)

`tests/test_paginate.py:10-12` · Confidence: high

- Problem: per_page is an input of the changed arithmetic, but every test that reaches the rounding uses per_page=5, so an implementation that bakes in that value passes all tests.
- Evidence:
  - fact: tests/test_paginate.py:7-16: page_count(10, 5), page_count(11, 5), page_count(0, 5) all use per_page=5; the zero case uses per_page=0 only on the rejection path.
  - fact: Mutant: replacing '(total + per_page - 1) // per_page' with '(total + 4) // per_page' in a worktree at head gives '7 passed'; page_count(1, 1) would return 5 instead of 1.
  - fact: Base 669de41 runs 6 tests green; the new test fails on the base (11 // 5 == 2), so the new test itself can fail.
- Reproducer:

  ```python
  def test_page_count_one_item_fills_a_page():
      assert page_count(1, 5) == 1

  def test_page_count_with_per_page_one():
      assert page_count(3, 1) == 3
  ```

- Retest: With page_count mutated to (total + 4) // per_page, at least one test fails; the new cases pass at head.
- Introduced by: 038a3d58e17a22a78d682b96627ba9f592f84eb4
