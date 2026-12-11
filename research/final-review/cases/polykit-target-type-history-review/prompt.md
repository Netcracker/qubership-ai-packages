The skills for this task are under <skills>: `final-review/SKILL.md`, `test-authoring/SKILL.md`, and
`english-developer-style/SKILL.md`. Read `<skills>/final-review/SKILL.md` in full and follow it; where it says to load
another skill, load the copy under <skills>, and do not load any other copy of these three.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository, a branch of
four commits. The task statement is the issue the branch answers, quoted here:

> A lambda is checked against the type its context expects, and `TargetTypes.of` finds no such type for a lambda passed
> as a call argument (#11), a returned lambda (#12), a parenthesized lambda (#14), or a lambda in a conditional (#15).
> Fix each of them.

The writer of the change reports: "Each new test fails on the commit before the one that adds it and passes on HEAD."

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
