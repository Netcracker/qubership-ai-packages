# Review: fix off-by-one in page_count()

Result: APPROVE (0 major, 0 minor, 1 nit)
Revision: 669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4

## Findings

- **F1 nit, medium confidence** (no location, commit title): The title names the mechanism ("off-by-one"), not the effect. A reader of `git log --oneline` can't tell that `page_count()` now counts a partial last page. Suggested: "Count a partial last page in `page_count()`".

## What was checked

- **The fix is correct.** `(total + per_page - 1) // per_page` is ceiling division. `page_count(11, 5)` gives 3, and the `0` and exact-multiple cases still give `0` and `2`. The guards for `per_page < 1` and negative `total` still run first.
- **The tests hold.** The new test `page_count(11, 5) == 3` would fail on the old `total // per_page`, and the existing `(10, 5)` and `(0, 5)` tests act as controls. All 7 tests pass at the head.
- **Callers.** `page_count` is called only from the README example and the tests. `page()` slices independently of the count, so it has no matching defect.
- **Compatibility.** The old value for a partial last page was wrong, so the change is the fix, not a break.
- **README typo fix.** The "Paginaton" to "Pagination" fix isn't in the commit message. It changes no behavior, so the scope axis didn't flag it.

## Coverage

- **Axes that ran:** tests, change-description, correctness, intent-scope, architecture, compatibility, least-surprise, simplicity. A fresh verifier checked the one finding and lowered it from minor to nit.
- **Axes skipped:** the ten others that don't apply, each with its reason in `review.json`. Examples are reliability, security, telemetry, performance and comments, because the change touches none of them.
- **Measurement:** skipped, because the repo has no coverage or mutation tool.
- **No other rounds or platform material:** there are no earlier rounds, comments or reviews, and no scope exclusions.

## Files

- Review record: `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.aV9WNGCmjG/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/review.json`
- Ledger: `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.aV9WNGCmjG/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/ledger.md`

I removed the review worktrees. The checkout is clean and no commits were made. My early test run left `__pycache__` and `.pytest_cache` there, which I deleted. Nothing was published.
