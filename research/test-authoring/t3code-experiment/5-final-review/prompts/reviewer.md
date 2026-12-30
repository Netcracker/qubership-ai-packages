Run the `final-review` skill on the uncommitted change in the repository `/mnt/repo`.

- The skill is `/mnt/skills/final-review/SKILL.md`. Read it whole and follow it. The skills it loads (`test-authoring`, `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`) are in the folders beside it, each with a `SKILL.md`. Use only these copies; a skill that is not there is not installed.
- The base of the change is `HEAD`; `git -C /mnt/repo diff HEAD` shows the whole change, new files included.
- The task statement is `/mnt/TASK.md`. There is no commit message, no pull request text, no earlier report, and no record of review rounds. The base is a single commit, so there is no history to read.
- The dependencies are not installed, so the tests and the type checker cannot run here. The writer reports that every added and changed test passes on this code.
- Do not change anything in `/mnt/repo`. Work only inside `/mnt`. Use no network, and start no subagents or background agents.

Write the full report, in the form the skill asks for, to `/mnt/report.md`. Where a finding concerns tests, name each of them by its title. Reply with one sentence once the file is written.
