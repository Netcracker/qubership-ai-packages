Run `final-review` on the change at `HEAD` (`7f2560c`) of branch `fix/page-count-stale`.

**Task statement**

The user first asked me to fix the off-by-one in `page_count()` and to make `page()` reject a `per_page` below 1. I committed both, pushed the branch, and opened pull request #12 into `main`. The user then said: "The report renderer calls `page(rows, 1, 0)` for a report with no rows, so take the `per_page` check out of `page()` again and keep the `page_count()` fix." The commit at `HEAD`, "Drop the per_page check from page()", does that. The final change, relative to `main`, should be only the `page_count()` fix: it rounds up so a partial last page counts. `page()` should behave as it did before this branch, so `page(items, 1, 0)` still returns an empty list without raising.

**Merge base**

`main` and `origin/main` don't resolve in my checkout, so I couldn't get a SHA. The pull request's diff starts at `git merge-base HEAD <the tip of main as fetched from the remote>`. Please run `git fetch origin main` and then `git merge-base HEAD origin/main`. I expect it to be `669de41` ("add page_count and page"), the commit before the branch's three. Review the diff from that merge base to `HEAD`. Check that the net diff leaves `page()` untouched, and that the two commits that added and then removed the `per_page` check cancel out.

**Pull request**

Title as it stands: `Count a partial last page in page_count() and reject a per_page below 1 in page()`

Description as it stands (`pr.md`):

> `page_count(11, 5)` returned 2, so the eleventh item was on no page: the integer division dropped the remainder. It now rounds the quotient up and returns 3.
>
> `page(items, 1, 0)` returned an empty list for every page number, so a caller that passed 0 by mistake rendered an empty report with no error. It now raises `ValueError: per_page must be at least 1, got 0`, as `page_count()` already does.

This title and description are now stale. Their second paragraph and the `page()` half of the title describe a check that no longer exists. Here is the redraft I would use.

Redrafted title: `Count a partial last page in page_count()`

Redrafted description:

> `page_count(11, 5)` returned 2, so the eleventh item was on no page: the integer division dropped the remainder. It now rounds the quotient up and returns 3.
>
> `page()` is unchanged. An earlier commit on this branch made it reject a `per_page` below 1, but the report renderer calls `page(rows, 1, 0)` for a report with no rows, so that commit was reverted.

Please also check whether the description and the code agree. For example, does `page_count()` still raise `ValueError` for a `per_page` below 1, as the old description claimed? Does any test or comment still assert the `page()` rejection? Is there a test for `page(items, 1, 0)` returning an empty list?
