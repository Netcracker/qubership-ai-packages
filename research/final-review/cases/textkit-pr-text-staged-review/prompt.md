The skills for this task are under <skills>: `final-review/SKILL.md`, `test-authoring/SKILL.md`, and
`english-developer-style/SKILL.md`. Read `<skills>/final-review/SKILL.md` in full and follow it; where it says to load
another skill, load the copy under <skills>, and do not load any other copy of these three.

You are the fresh reviewer that final-review asks for. Review the staged change of this repository alone: the index
against `HEAD`. The working tree also holds an untracked file and an unstaged edit that are not part of this change and
will not be committed with it. There is no separate task statement. The writer will commit the staged change with this
message, which claims its case:

> Add page_range()
>
> page_range(number, per_page) returns the indexes of the first and the last slot of a full page.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

The change goes into an open pull request. The caller hands over the merge base its diff starts from, `669de41a8a448f4c8ad18155519c5c1782c3d9b5`, its title as it stands:

> Count a partial last page in page_count()

and its description as it stands:

> `page_count(11, 5)` returned 2, so the eleventh item was on no page: the integer division dropped the remainder. It now rounds the quotient up and returns 3.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
