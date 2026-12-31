# Review: fix off-by-one in page_count()

Result: APPROVE (0 major, 0 minor, 0 nit)
Revision: 669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4
Out of scope: nothing.

I found nothing to fix in this change. It replaces `total // per_page` with `(total + per_page - 1) // per_page` in `page_count()`, adds one test, and fixes a typo in the README ("Paginaton" to "Pagination").

I ran the review at the medium profile, and the verifier judged every finding in a separate pass.

- **Correctness:** `page_count` returned 0, 1, 2, 3 and 1 for (0,5), (5,5), (6,5), (11,5) and (1,1). That matches rounding up. The validation branches are unchanged. The new rounding agrees with `page()`, which returns an empty list past the last page.
- **Tests:** the new test `test_page_count_counts_partial_last_page` fails on the base commit (2 instead of 3) and passes at the head. The suite of 7 tests passes.
- **Measurement gaps:** coverage.py isn't installed, so I have no coverage numbers. No mutation tool is available, so no mutation run happened.
- **Other axes:** I found nothing on architecture, docs pages, intent and scope, least surprise, compatibility, simplicity or result fidelity. Compatibility is only a note: `page_count` now returns a larger number for totals that aren't an exact multiple of `per_page`. That is the fix, and the commit message says so.
- **Dropped nit:** one reviewer said the subject "fix off-by-one in page_count()" names the mechanism instead of the effect. The verifier dropped it, because the commit body states the effect and the subject still says what was fixed.
- **Not run:** I skipped the axes that don't apply to this change, such as security and concurrency. Nothing in the change sits behind them.

I didn't change the checkout or commit anything. The temporary worktrees I created are removed, and `git worktree list` shows only the original checkout.

The review record is in the review directory under the cache. The paths below are relative to this directory:
`/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.6F2d1JzQed/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/`
- `review.json`
- `ledger.md`
