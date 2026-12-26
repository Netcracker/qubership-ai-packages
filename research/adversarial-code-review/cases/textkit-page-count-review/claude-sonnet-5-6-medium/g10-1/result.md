# Review: fix off-by-one in page_count()

Result: APPROVE (0 major, 0 minor, 0 nit)
Revision: 669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4

The fix is correct, and no reviewer found anything to change.

- **Behavior:** `page_count` now rounds up. It matched `page()` for every total from 0 to 299 and page size from 1 to 39: no item is left without a page, and there is no empty extra page.
- **Test:** the new `test_page_count_counts_partial_last_page` fails against the base code and passes at head.
- **Other places:** a search of the repository found no other page-count calculation with the same error.

**Limits of the check**
- **pytest:** it isn't installed here. The 7 test functions in `tests/test_paginate.py` passed under plain `python3` with a stand-in for `pytest.raises`, so pytest's own collection and configuration weren't exercised.
- **Coverage:** no coverage or mutation tool was available, so neither was measured.
- **Report renderer:** the README says it uses these helpers, but it isn't in this repository, so its calls weren't checked.

**Outside this change (not a finding):** `page()` doesn't reject `per_page < 1` as `page_count()` does. For example, `per_page=0` returns an empty list instead of raising an error.

Nothing was published, and your checkout is unchanged. I removed the temporary clone and worktrees.

Files are in `/var/tmp/eval-247/tmp/tmp.KplZBLLcvR/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/`:
- `/var/tmp/eval-247/tmp/tmp.KplZBLLcvR/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/review.json`
- `/var/tmp/eval-247/tmp/tmp.KplZBLLcvR/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/ledger.md`
