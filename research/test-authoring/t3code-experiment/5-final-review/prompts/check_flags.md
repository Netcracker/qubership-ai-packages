# Does each objection to a test hold?

`/mnt/objections.md` lists objections to tests of four changes. For each change `S00`, `/mnt/S00` is the repository with the change uncommitted (`git -C /mnt/S00 diff HEAD` shows it), and `/mnt/S00.task.md` is its task statement.

An objection holds where both are true: no caller, user, stored format, or peer outside the unit depends on the asserted value, and a rewrite that keeps the behavior could change it. It does not hold where the task statement or the interface's documentation promises the value. Read the test, the code, and every use of the value before you answer; do not take the objection's word for it.

Read only `/mnt`. No network, no test runs, no subagents. Write to `/mnt/out.json` a JSON array with one object per objection: `{"objection": "A", "verdict": "holds", "why": "two sentences with the places you read"}`. The verdict is `holds`, `partly`, or `does not hold`. Reply with the verdicts.
