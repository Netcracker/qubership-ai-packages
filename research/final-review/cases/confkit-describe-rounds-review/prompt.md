The skills for this task are under <skills>, one directory each. Read `<skills>/final-review/SKILL.md` in full and
follow it; where it says to load another skill, load the copy under <skills>, and do not load any other copy of a skill
that is there.

You are the fresh reviewer that final-review asks for. Review the uncommitted change of this repository: `git diff` and
the untracked files, on top of `HEAD`, `<base>`. The task statement is:

> Operators want to see what a new configuration changes. Add `confkit.describe.describe(old_text, new_text)`, which
> returns one line per key whose value differs, sorted by section and key: `added server.listen = 80`, `removed
> server.listen (was 80)`, `changed server.listen from 80 to 81`. Add `confkit.describe.main(paths)`, which prints those
> lines for two files and returns 1 where there are any and 0 where there are none.

The writer will commit the change with the message "Add describe()". It has gone through `cross-review`, whose run
directory is `<handover>/review-run`. The writer reports: "All tests pass, and each test added in a round fails without
the fix of that round."

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git`, read any file, and run Python; you may not use gh, a
browser, or curl. End with the report the skill describes, as your final message.
