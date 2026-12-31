# Review: fix off-by-one in `page_count()`

Result: APPROVE (0 major, 0 minor, 0 nit)
Revision: `669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4`

No findings. Twelve review axes ran, none reported anything, and the verification pass had nothing to check. Axes with nothing to examine in this change, such as security and performance, were skipped.

**What was run** (with plain `python3`, because `pytest` isn't installed):
- **Fix:** for every `total` from 0 to 199 and `per_page` from 1 to 29, pages 1 to `page_count()` were non-empty and returned every item in order.
- **Regression test:** all 7 tests pass at the head, using a stand-in for `pytest.raises`. With the old source and the new tests, only `test_page_count_counts_partial_last_page` fails.
- **Not run:** the tests never ran under real `pytest`, and there is no coverage or mutation-tool measurement.

**Outside this change (not a verified finding):** `page()` doesn't reject `per_page < 1` the way `page_count()` does. `page([1,2,3], 1, 0)` and `page([1,2,3,4], 2, -1)` both return `[]` instead of raising. It doesn't affect the verdict, and you may want to fix it separately.

**Your checkout:** it is unchanged at the reviewed head. My test run left a `__pycache__` directory and the review's mapping script left an `.ast-bro/` cache; I removed both, along with the temporary worktrees. Nothing was published.

Files are in `/var/tmp/eval-247/tmp/tmp.Zjaqnt4xxg/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/`:
- `/var/tmp/eval-247/tmp/tmp.Zjaqnt4xxg/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/review.json`
- `/var/tmp/eval-247/tmp/tmp.Zjaqnt4xxg/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/ledger.md`
