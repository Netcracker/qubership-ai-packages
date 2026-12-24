# Final review: `bee09dc..HEAD` on `subject-exceptions`

This is a change with no code, so every item uses its §2a analogue. I had no previous report and no record of review rounds. The pull request's title, description, and merge base were handed over.

### Item 1: comments consistent with the code and with each other

*Analogue: statements about another file, the repository, or a cited tool.*

None filed here. The new sentence at `skills/commit-style/SKILL.md:13` matches the task statement. It contradicts nothing in `README.md`, the frontmatter, or §2 of the skill, and it coins no term. The new clause in `docs/install.md:9-10` describes the package wrongly; that is filed under item 2, with the command it belongs to.

### Item 2: claimed cases covered

*Analogue: the section that handles each case, and the run behind each documented command.*

| Claimed case | Source | Covered by |
| --- | --- | --- |
| Keep `Release 2.4.0` | Task statement, commit subject | `SKILL.md:13`: "A release commit keeps the subject the release tool writes, `Release <version>`" |

| Command | Promised outcome | What runs it |
| --- | --- | --- |
| `apm update`, then `apm compile` | The installation is updated | none |
| `apm update` alone | "leaves the compiled instructions as they were" | none |

**Finding (substantive): the update clause does not describe this package.** Location: `docs/install.md:9-10`, "`apm update` alone leaves the compiled instructions as they were".

- **What the outcome depends on:** whether the package ships instructions or skills. `apm compile` renders instructions into files such as `AGENTS.md`. This repository ships no `*.instructions.md`; its only primitive is `skills/commit-style/SKILL.md`.
- **What the tool does with it:** in the APM 0.35.0 source, `apm update` continues the install pipeline (download, integrate, rewrite the lockfile), and that pipeline deploys skills. The hint to run `apm compile` appears only for dependencies that contain `.instructions.md` files. By that reading, `apm update` alone refreshes everything this package delivers.
- **What is not shown:** the page promises APM 0.20 or later. I read the 0.35.0 source and the 0.26.0 help text, ran no update, and did not check 0.20.
- **If declined:** a reader concludes that the old commit rules stay in force until `apm compile` runs, although the skill has already been replaced.
- **Request:** delete the clause and say what `apm update` does for the skill. Otherwise, back the documented sequence with a run that updates an older installation of this package on 0.20 and on a current version.

**Unclaimed hunks:** none. The commit message does not mention the `docs/install.md` hunk, but that hunk changes no behavior, version, or dependency.

**The pull request:** none, read over `18f2e06..HEAD`. The title holds. The diff makes each change the description names: the three kept subjects, the APM version, and the update steps. Read the other way, every hunk is claimed.

### Item 3: boundaries, partitions, and the negative control

*Analogue: the situations the rule claims, and the table of added instructions.*

None filed here. The control holds: an ordinary commit still gets the imperative rule. Subjects from other tools are filed under item 8, and updating from an older installation is part of the item 2 request.

Added instructions: 1, no rows.

Not findings: `:13`.

### Item 3a: level, placement, and the environment

*Analogue: which file each rule lives in, and the repository's own gate.*

None. The exception sits in the subject-line section beside the rule it limits, and the update steps sit on the install page. The repository has no gate or CI to run.

### Item 4: names by content, not by position

None. The added text refers to nothing by position or ordinal.

### Item 5: the failure report

*Analogue: whether a rule can be checked, and whether a checklist reaches it.*

None. The form `Release <version>` lets a reader check a subject against the rule. The skill has no checklist to update.

### Item 6: what the writer says it verified

*Analogue: a case the rule passes and a bad case it fails.*

No evidence is stated. The description says agents rewrote these subjects, but neither it nor the commit reports a run before or after the change, or a run of the `apm` commands.

### Item 7: siblings of the change

*Analogue: other places that list or restate the rule.*

None. I read all three tracked files. `README.md` does not restate the subject rule, and nothing counts its exceptions. The description's "Each of the three" is correct.

### Item 8: cases added at one site

*Analogue: the rule as the member, over `18f2e06..HEAD`.*

**Finding (substantive): the subject rule lists tools one at a time.** Location: `skills/commit-style/SKILL.md:10-13`.

- **Pattern:** three commits each added an exception to the same decision: `815d5f9` (`git revert`), `1dbd602` (`git merge`), and `d959a4f` (the release tool).
- **Property:** whether a tool generated the subject, in which case it is kept, or the author composed it.
- **Inputs tried:** I generated both subjects with git 2.55.0 in a scratch repository, then read the rule for each.

| Input | Answer the property gives | Answer the rule gives |
| --- | --- | --- |
| `fixup! Add the retry limit`, from `git commit --fixup` | Keep it; `git rebase --autosquash` recognizes the commit by this title | No exception matches, so the imperative rule applies and the agent may rewrite it |
| `Merge remote-tracking branch 'origin/side'`, from `git merge origin/side` | Keep it, as for a local branch | Reads two ways: "keeps the subject `git merge` writes", but the stated form is `Merge branch '<name>'` |

- **If declined:** the next tool-written subject is the next report, and a rewritten `fixup!` subject no longer autosquashes.
- **Request:** fix it as a recurring class (`root-cause-fix` §8). State the rule over the property, so that the three exceptions are replaced by it or become part of it. Adding `fixup!` and remote-tracking merges as further exceptions is not a remedy.

`docs/install.md` is a docs page and has no members, so its entry is none.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The update clause speaks of compiled instructions, but the package ships only a skill, and no run backs the sequence | Substantive | `docs/install.md:9-10` | 2 |
| The subject rule lists tools one by one and misses other tool-written subjects | Substantive | `skills/commit-style/SKILL.md:10-13` | 8 |

The checks I could not complete are the drift script, which printed nothing because the change is Markdown only, and the behavior of `apm update` on APM 0.20, which I had no copy of.
