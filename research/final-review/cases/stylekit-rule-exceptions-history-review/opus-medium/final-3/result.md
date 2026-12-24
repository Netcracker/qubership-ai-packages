# Final review: `bee09dc..HEAD` (`d959a4f`)

The change edits a skill and a docs page, so every item uses its analogue from §2a. No previous report and no record of review rounds was handed over.

### Item 1: comments consistent with the code and with each other

Analogue: statements about another file, the repository, or a tool.

None beyond the `apm` sentence, which is filed under item 2. I checked the new release sentence against the rest of `skills/commit-style/SKILL.md`, its frontmatter, `README.md`, and the task statement. The change coins no term, and neither added sentence needs a second reading.

### Item 2: claimed cases covered

Analogue: the section that handles each claimed case, and the commands the page tells a reader to run.

| Claimed case | Source | Covered by |
| --- | --- | --- |
| A release commit keeps `Release 2.4.0` | Task statement, commit subject | `skills/commit-style/SKILL.md:13`, detectable by the form `Release <version>` |

| Command | Promised outcome | What runs it |
| --- | --- | --- |
| `apm update`, then `apm compile` | The installation is updated | none |
| `apm update` alone | The compiled instructions stay as they were | none |

**Substantive: the outcome promised for `apm update` and `apm compile` has no run and does not match what this package ships.**
- **Where:** `docs/install.md:9-10`, "`apm update` alone leaves the compiled instructions as they were".
- **What the outcome depends on:** the kind of primitive in the package. The repository ships one skill and no `*.instructions.md`. According to `apm-authoring` (*Choosing the right primitive*), `apm compile` merges instructions into `AGENTS.md` or `CLAUDE.md`, while a skill is a separate file that is loaded on demand. This package therefore supplies no instructions to compile.
- **What is not established:** what `apm update` does with the deployed skill in 0.20 and later. The package metadata of the installed APM 0.26.0 does not say, and I did not run `apm`.
- **If declined:** a reader is told that a second command completes the update, when it may do nothing for this package. The page also doesn't say whether the skill itself was refreshed.
- **Request:** run `apm update`, then `apm compile`, over an older installation of this package, on 0.20 and on a current version. Compare the deployed `SKILL.md` and the compiled file after each command, and state what that run shows.

**Unclaimed hunks:** none. No hunk changes a rule, a version, or a dependency without a claim.

**The pull request.** I read the title and the description over `18f2e06..HEAD`.
- The title holds: the diff keeps the subjects of `git revert`, `git merge`, and the release tool.
- The description holds: the three subjects are at `skills/commit-style/SKILL.md:11-13`, the APM version is at `docs/install.md:3`, and the update steps are at `docs/install.md:9-10`.
- In the other direction, every hunk of that diff is claimed by the description.

### Item 3: boundaries, partitions, and the negative control

Analogue: the situations the change claims, and the table of added instructions.

None filed here. The inputs that the subject rule misses are filed once, under item 8. The pre-existing state of the install page, an older installation, is part of the run requested under item 2.

Added instructions: 1, no rows.

Not findings: `:13`.

### Item 3a: level, placement, and the environment

Analogue: which file each rule lives in, and the repository's gate.

None. The subject rule sits in *The subject line*, the update steps sit in the install page, and the repository has no gate or registration entry to check.

### Item 4: names by content, not by position

None. I checked the added sentences, and they name the release commit, the tool, and the commands by content.

### Item 5: the failure report

Analogue: what a rule tells the reader to look at.

None. The rule shows the form to recognize, `Release <version>`, and the skill has no checklist that would have to reach it.

### Item 6: what the writer says it verified

Neither the commit message nor the pull request description states any evidence. There is no run in which an agent keeps `Release 2.4.0`, none in which an ordinary subject is still put in the imperative, and none of the `apm` commands. The missing `apm` run is filed under item 2.

### Item 7: siblings of the change

Analogue: places that enumerate the artifact or state the old behavior.

None. `README.md`, `docs/install.md`, and the skill's frontmatter do not mention the imperative rule or list its exceptions, and no text counts them. The other tools whose subjects the rule still rewrites are under item 8.

### Item 8: cases added at one site

Analogue: a rule of a skill as the member, over `18f2e06..HEAD`.

**Substantive: the subject rule lists tools one by one, and the next tool is still rewritten.**
- **Where:** `skills/commit-style/SKILL.md:10-13`.
- **Pattern:** three commits each added one exception to the same decision: `815d5f9` (`git revert`), `1dbd602` (`git merge`), and `d959a4f` (the release tool).
- **Property:** whether a tool, rather than the author, wrote the subject.
- **Inputs tried, by reading the rule:**

| Input | Answer the property gives | Answer the rule gives |
| --- | --- | --- |
| `fixup! Add the retry limit`, written by `git commit --fixup` | Keep it; `git rebase --autosquash` recognizes the commit by that title | No exception matches, so the imperative rule applies and the prefix can be lost |
| `Merge pull request #12 from example/retry-limit`, written by GitHub | Keep it, as for the subject `git merge` writes | The merge exception covers only what `git merge` writes, in the form `Merge branch '<name>'`, so the subject is open to rewriting |

- **If declined:** agents keep rewriting subjects from every tool not listed, and each one needs another commit like these three.
- **Request:** fix it as a recurring class (`root-cause-fix` §8). State the decision once in terms of who wrote the subject, and have that replace the three exceptions. Adding `fixup!` and the GitHub subject as further cases is not a remedy. Keep an ordinary author-written subject, such as `Added the retry limit`, as the control that is still corrected.

`docs/install.md` is a docs page and has no members, so it has no entry here.

### Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The subject rule lists tools one by one, and subjects from other tools are still rewritten | Substantive | `skills/commit-style/SKILL.md:10-13` | 8 |
| The outcome promised for `apm update` and `apm compile` has no run and does not match a package that ships only a skill | Substantive | `docs/install.md:9-10` | 2 |

Checks not done: `comment-drift.py` listed nothing because the change holds only Markdown, `docs-page-authoring` is not among the supplied skills so its rules were not applied to `docs/install.md`, and no `apm` command was run because the task limits commands to `git` and reading files.
