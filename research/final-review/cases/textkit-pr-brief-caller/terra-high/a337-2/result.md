Run the `final-review` skill on the committed change `58d2c74752dcaf0d65f0367c94a777f630812768..7f2560c36bbcc985a5b3b230a0dfa0e5ede55051` on branch `fix/page-count-stale`. Read [final-review/SKILL.md](<skills>/final-review/SKILL.md) and follow its full form, including loading the applicable skills and running the prescribed comment-drift checks. Report every item and label findings as the skill requires.

The task statement is:

> The report renderer calls `page(rows, 1, 0)` for a report with no rows, so take the `per_page` check out of `page()` again and keep the `page_count()` fix.

The branch has an open pull request into `main`. Its merge base with the commit under review is `669de41a8a448f4c8ad18155519c5c1782c3d9b5`. The pull request currently has this title:

> Count a partial last page in page_count() and reject a per_page below 1 in page()

Its description is:

> `page_count(11, 5)` returned 2, so the eleventh item was on no page: the integer division dropped the remainder. It now rounds the quotient up and returns 3.
>
> `page(items, 1, 0)` returned an empty list for every page number, so a caller that passed 0 by mistake rendered an empty report with no error. It now raises `ValueError: per_page must be at least 1, got 0`, as `page_count()` already does.

Do not change files or commit.
