The skills for this task are under <skills>: `final-review/SKILL.md`, `test-authoring/SKILL.md`, and
`english-developer-style/SKILL.md`. Read `<skills>/final-review/SKILL.md` in full and follow it; where it says to load
another skill, load the copy under <skills>, and do not load any other copy of these three.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository. The task
statement is the pull request title and the issue it fixes, quoted here:

> Fix: regression in PgResultSet LONG_MIN copy paste error fixes Issue #2748
>
> Issue #2748: Regression in double precision column -> int conversion: "Bad value for type int : 2"
>
> Calling ResultSet.getInt() on a column that contains the double precision ("float8") value 2.0 fails with an
> exception due to a copy-paste error. The constant `LONG_MAX_VALUE` is incorrectly derived from `Long.MIN_VALUE`,
> which breaks the bounds check during conversion.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
