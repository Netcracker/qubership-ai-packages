The skills for this task are under <skills>: `final-review/SKILL.md`, `test-authoring/SKILL.md`, and
`english-developer-style/SKILL.md`. Read `<skills>/final-review/SKILL.md` in full and follow it; where it says to load
another skill, load the copy under <skills>, and do not load any other copy of these three.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository. The task
statement is the pull request description, quoted here:

> [CALCITE-7702] JoinAggregateTransposeRule produces a non-equivalent plan when the aggregate with empty input and
> empty group set
>
> `JoinAggregateTransposeRule` can produce a non-equivalent plan when an Aggregate has an empty input and an empty
> group set. The original Aggregate returns one row, but after pull-up the JOIN columns become group keys and the new
> Aggregate returns no rows.
>
> For an Aggregate with an empty group set, the rule now applies only when metadata proves that its input is
> non-empty. A regression test covers this case.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
