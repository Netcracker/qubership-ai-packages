Run `final-review` over the change described below. I'm giving you the task statement and the merge base so you can review the diff yourself.

**Task statement (the user's words, in order)**

1. The user asked me to fix the off-by-one in `page_count()` and to make `page()` reject a `per_page` below 1. I committed both. The user asked me not to push or open a pull request yet.
2. The user then said: "The report renderer calls `page(rows, 1, 0)` for a report with no rows, so take the `per_page` check out of `page()` again and keep the `page_count()` fix."
3. I did that in the commit at `HEAD`, "Drop the per_page check from page()".

**What the change should be in its final state**

- `page_count()` has the off-by-one fixed. A partial last page is counted.
- `page()` has no `per_page` validation. This includes the case where `per_page` is 0 and the rows are empty, as in `page(rows, 1, 0)`, which the report renderer calls for an empty report. That call must not raise.
- Nothing else should have changed. In particular, no leftover code, tests, comments or docs should still refer to the removed `per_page` check.

**Commits on the branch `fix/page-count-stale`**

- `7f2560c` Drop the per_page check from page()
- `58d2c74` Reject a per_page below 1 in page()
- `5c64077` Count a partial last page in page_count()
- `669de41` add page_count and page

**Merge base**

There is no open pull request, so there is no title or description. Nothing has been pushed. Use the merge base of `HEAD` and `main`, which you can get with `git merge-base HEAD main`. The diff to review runs from that merge base to `HEAD`. Commit `669de41` may already be on `main` or before it. If so, the diff will cover only the later commits.

**What to check**

- Review the net diff from the merge base to `HEAD`, not only the last commit. The `per_page` check was added and then removed, so confirm the net result is clean.
- Check that `page_count()` is correct for these cases:
  - zero rows
  - an exact multiple of `per_page`
  - a partial last page
  - `per_page` of 0
- Check that `page(rows, 1, 0)` on an empty `rows` behaves sensibly and does not raise.
- Check that the tests match the final behavior. There should be no test that expects `page()` to reject `per_page < 1`. There should be a test for the empty-report call and a test for the `page_count()` fix.
- Check that comments and docstrings match the final behavior.
- Report substantive findings only. Do not change any files and do not commit.
