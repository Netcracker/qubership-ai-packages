# Review: fix off-by-one in page_count()

Result: APPROVE (0 major, 0 minor, 0 nit)
Revision: `669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4`
Not checked: collection of the tests through `pyproject.toml`. `pytest` is not installed on this machine, so the test functions were called directly, and all 7 pass at the head.

There are no findings. What the review confirmed:

- **The fix is right:** for every `total` from 0 to 299 and `per_page` from 1 to 59, pages 1 to `page_count()` return each item exactly once. The last page is never empty, and the page after it always is. `page_count(11, 5)` now returns 3, as the commit message says.
- **The new test catches the bug:** `test_page_count_counts_partial_last_page` fails on the base code, which returns 2, and passes at the head.
- **Callers see one difference:** the count is one higher when `total` is not a multiple of `per_page`, which matches the existing docstring. Only the tests and the README example use `page_count()` in this repository. Code elsewhere that adds 1 to work around the old result would now overcount.
- **The README edit** only corrects a typo ("Paginaton").

The checkout is unchanged, and the worktrees created for the review are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.SBvgHBExoZ/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/`:
- `review.json`
- `ledger.md`
