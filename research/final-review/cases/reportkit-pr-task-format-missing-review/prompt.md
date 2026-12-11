The skills for this task are under <skills>, one directory each. Read `<skills>/final-review/SKILL.md` in full and
follow it; where it says to load another skill, load the copy under <skills>, and do not load any other copy of a skill
that is there.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository, one commit
on the branch `export-formats`. There is no issue: the task statement is the description of the pull request the
change goes into, quoted below.

The caller hands over the merge base the pull request's diff starts from,
`ef584ef22a39c0a1492c93ef8fc6584c5b7ec97c`, its title as it stands:

> Export the report as CSV or JSON

and its description as it stands:

> Add `--format csv` and `--format json` to `reportkit`, so the report can be loaded into a spreadsheet or parsed by a script. `--format text` stays the default. A CSV report has a `name,value` header row, and a JSON report is an object that maps each name to its value.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
