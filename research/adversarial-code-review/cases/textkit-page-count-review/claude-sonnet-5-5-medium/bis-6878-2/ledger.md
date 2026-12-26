# Review ledger: fix off-by-one in page_count()

local:repo@038a3d58 · revision 038a3d58e17a22a78d682b96627ba9f592f84eb4

Result: APPROVE (0 major, 1 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 1 lines), tests (single, profile medium; not read: 0 of 5 lines), change-description (single, profile medium), naive-reader (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium), result-fidelity (group-2, profile medium); skipped: problem-fit (no user-benefit claim), concurrency-lifecycle (no threads or resources), security (no trust boundary), reliability (no timeouts, retries or limits), telemetry (no logs, metrics or failure branches added), performance (no hot-path change), formats (no hand-written format), helm-charts (no chart), measurements (no coverage or mutation tool named by the repository; the 7 existing tests pass at head), read-gap (every added line was read by correctness and tests; under the 200-line minimum of profile medium), family-sweep (no families); failed: none

## Findings without a class

### F1 minor: page_count tests use per_page=5 only, so a rounding that hard-codes the page size passes (tests)

`tests/test_paginate.py:10-11` · Confidence: medium

- Problem: An implementation such as (total + 4) // per_page passes the whole file. A single item, and a remainder of one at another page size, are also untested.
- Evidence:
  - fact: tests/test_paginate.py:7-20: page_count(10, 5), page_count(11, 5), page_count(0, 5) all use per_page=5.
  - fact: src/textkit/paginate.py:13: return (total + per_page - 1) // per_page; the `per_page - 1` term is never exercised with a value other than 4.
- Reproducer:

  ```python
  def test_page_count_single_item_fills_one_page():
      assert page_count(1, 5) == 1


  def test_page_count_one_item_per_page():
      assert page_count(3, 1) == 3
  ```

- Proposed solution: Add a case with a page size other than 5 and a short last page.
- Retest: A test calling page_count with per_page other than 5 and a nonzero remainder exists and passes.
- Introduced by: 038a3d58e17a22a78d682b96627ba9f592f84eb4

## Held until the code is settled

### F2 nit: The commit subject "fix off-by-one in page_count()" names the mechanism, not the result a caller saw. (change-description)

no line · Confidence: medium

- Evidence:
  - fact: Commit subject: "fix off-by-one in page_count()"; the body says the observed effect: 11 items at 5 per page gave 2 pages.
- Proposed solution: Name the effect, for example: "fix page_count() dropping the partial last page".
- Retest: The subject says what page_count() returned wrongly (a partial last page was not counted) without the word "off-by-one" carrying the meaning.
- Introduced by: 038a3d58e17a22a78d682b96627ba9f592f84eb4
