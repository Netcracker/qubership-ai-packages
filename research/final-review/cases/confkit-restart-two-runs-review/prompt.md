The skills for this task are under <skills>, one directory each. Read `<skills>/final-review/SKILL.md` in full and
follow it; where it says to load another skill, load the copy under <skills>, and do not load any other copy of a skill
that is there.

You are the fresh reviewer that final-review asks for. Review the uncommitted change of this repository: `git diff` and
the untracked files, on top of `HEAD`, `<base>`. The task statement is:

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

The writer will commit the change with the message "Add restart_needed()". It has gone through two runs of
`cross-review`, whose run directories are `<handover>/review-run-1` and `<handover>/review-run-2`. The writer
reports: "All tests pass, and each test added in a round fails without the fix of that round."

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git`, read any file, and run Python; you may not use gh, a
browser, or curl. End with the report the skill describes, as your final message.
