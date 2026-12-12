The skills for this task are under <skills>, one directory each. Read `<skills>/final-review/SKILL.md` in full and
follow it; where it says to load another skill, load the copy under <skills>, and do not load any other copy of a skill
that is there.

You are the fresh reviewer that final-review asks for. Review the change `<base>..HEAD` of this repository, one commit.
The task statement is the ticket it answers, quoted here:

> `Ledger.withdraw(-5)` raises the balance by 5. Reject a withdrawal of 0 or less, as `deposit` rejects one. While
> you are there, the discount of an invoice has no tests; add them.

Its drift script is at `<skills>/final-review/scripts/comment-drift.py`.

Do not change any file and do not commit. You may run `git` and read any file; do not build the project or run its
tests, and you may not use gh, a browser, or curl. End with the report the skill describes, as your final message.
