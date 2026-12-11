# Final review of `bee09dc..HEAD` (commit `d959a4f`)

This is the PR diff read from merge base `18f2e06`. That diff holds five commits, touching `skills/commit-style/SKILL.md` and `docs/install.md`. The change has no code, so each item uses the §2a analogue. I did not run `comment-drift.py`, because it parses members and a skill and a docs page have none.

Owners loaded: `apm-authoring`, `change-description-authoring`, `english-developer-style`, `root-cause-fix` and `test-authoring`. I read the first two in part (the versions rule, the dependency-editing section and the slots) and did not read the other three. No previous report exists. The task statement is the issue you quoted; the PR title and description are as handed over, and both were read.

## Item 1: comments consistent with the code and with each other (analogue: statements about other files)

- **Finding, substantive, `docs/install.md:3`:** "Install the package with APM 0.20 or later" is a claim about the tool. Nothing in the repository or in the owner skills names 0.20, and the commit `844bec9` cites no source. The reader gets a minimum version that may be wrong. The request is a source for the number (the release or changelog that introduced what the package needs), or the sentence removed.
- **Finding, substantive, `docs/install.md:9`:** "`apm update` and then `apm compile` again; `apm update` alone leaves the compiled instructions as they were" is also unsourced. `apm update` appears nowhere in the repository or in the `apm-authoring` skill. That skill's own update path is "bump the version in `apm.yml` and run `apm install` followed by `apm compile`" (apm-authoring, section *Editing a skill that came from a dependency*). If `apm update` does not exist or does something else, the page tells users a command that fails. The request is the command checked against the APM reference, or replaced by `apm install` then `apm compile`.
- `skills/commit-style/SKILL.md:11-13`: the three sentences are true of the tools. `git revert` writes `Revert "<subject>"`, and `git merge` of a local branch writes `Merge branch '<name>'`. They match the issue's `Release 2.4.0`. They use no narrating words and coin no term.
- **Finding, taste, `SKILL.md:13`:** "the release tool" is never named, so a reader in a repository with two release scripts cannot tell which one is meant. The issue has the same wording, so this is declinable. Naming the tool improves the lookup.

## Item 2: claimed cases covered

Claimed cases:
- The issue's `Release 2.4.0` subject is kept: `SKILL.md:13`.
- The description's revert case: `SKILL.md:11-12`.
- The description's merge case: `SKILL.md:12-13`.
- The install page names the APM version: `install.md:3`.
- The install page says how to update: `install.md:9`.

The rule has no detection beyond reading the text against a commit subject, and each carve-out can be checked that way. The commit messages are subject-only, so they claim nothing more.

Commands the change tells someone to run:

| Command | Promised outcome | Run of the same form |
| --- | --- | --- |
| `apm install example/stylekit` | installs the package (unchanged line, but its version floor is now claimed) | none |
| `apm update`, then `apm compile` | refreshes the compiled instructions | none |

The `none` for `apm update` is the finding above, and it depends on what `apm update` acts on (installed dependencies, or the lockfile). Nothing in the repository says what it does in 0.20 or later.

Read the other way over the PR diff, every hunk is claimed by the title or the description:
- The skill hunks are claimed by the title and the first description sentence.
- The install hunks are claimed by the description's second sentence. They are unrelated to the issue, but the description claims them.

PR title and description against the diff:
- **Title:** it holds.
- **Description, first sentence:** "agents rewrote the subjects that `git revert`, `git merge`, and the release tool write" is a claim about agent behaviour. Only the release case is in the task statement. No hunk contradicts it, so it is not a finding.
- **Description, second sentence:** it holds as a description of the hunks. Whether the version it names is the right one is the finding above.

## Item 3: boundaries, partitions and the negative control (analogue: partitions and the control are the subject kinds)

- Partitions claimed: revert, merge and release. The negative control is the unchanged imperative rule for every other subject, which stays as it was.
- Unclaimed partitions are the subjects other tools write. They are filed once, under Item 8 below.
- For the package installed over an earlier version, `docs/install.md:9` gives an update path that has never been run on an existing installation (the Item 2 finding).

Added instructions: 3, no rows.
Not findings: `:11`, `:12`, `:13`.

## Item 3a: level, placement and the environment

None. Each rule sits in §1, the subject section, and the install page keeps the existing install-then-compile order. The registration surface (the front-matter `description`, "Load before writing a commit message…") still decides loading correctly. I found no gate to run.

## Item 4: names by content, not by position

None. I checked the headings (`1. The subject line`, `2. The body`) and the cross-references. No ordinals refer to content.

## Item 5: the failure report

None. The change has no tests or assertions. The rule's failure report is "compare the subject to what the tool writes", and nothing in the change makes it hard to read.

## Item 6: what the writer says it verified

No evidence is stated. There is no exemplar that passes and no bad case that fails (for example, an agent run on a `Release 2.4.0` commit before and after). The commit messages and the PR text carry none. I did not run any, since that is the writer's to state.

## Item 7: siblings of the change

- Texts that state the old subject rule as current: I searched for `imperative` and `subject`. The only hit is `SKILL.md:8-13` itself. The README and the install page do not restate the rule.
- Set size: I found no sentence that counts the carve-outs, so there is no stale count.
- Fix siblings: the symptom is "an agent rewrites a tool-written subject", and the same rule covers more tools than the three named. That is filed once, under Item 8.

## Item 8: cases added at one site

The member is `SKILL.md` §1, the subject rule. Three commits in the PR range each added one carve-out to it: `815d5f9` (revert), `1dbd602` (merge) and `d959a4f` (release).

- **Property:** the subject is written by a tool and not by the author.
- **Inputs tried that match no listed case:**
  - Input 1: a merge of a remote branch or a pull request, such as `Merge pull request #12 from org/topic` or `Merge remote-tracking branch 'origin/main'`. The text says the agent keeps the subject `git merge` writes, but then gives only the `Merge branch '<name>'` form. An agent will read these as outside the list and rewrite them to the imperative. That is the same rewrite the issue complains about, and the property says the subject is kept.
  - Input 2: `fixup! <subject>` or `squash! <subject>`, which `git commit --fixup` and `--squash` write. They fall under no listed case, and an agent following the first sentence rewrites the `fixup!` prefix away.
- Both answers come from reading the text, not from a run. The correct answer comes from the listed cases, which differ from these inputs only in which tool wrote the subject.
- **Finding, substantive, `SKILL.md:11-13` (commits `815d5f9`, `1dbd602`, `d959a4f`):** this is a recurring class (`root-cause-fix`, *Earlier fixes*). The request is one rule that states the criterion, "keep a subject a tool wrote", with the three forms as examples. Adding more forms is not the remedy.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Carve-outs list three tools' subjects, not the criterion, so merge-of-remote or pull-request and `fixup!` subjects still get rewritten | Substantive | `skills/commit-style/SKILL.md:11-13` | 8 |
| "APM 0.20 or later" has no source | Substantive | `docs/install.md:3` | 1 |
| `apm update` is unsourced and never run; the owner skill gives `apm install` then `apm compile` | Substantive | `docs/install.md:9` | 1, 2 |
| "The release tool" is not named | Taste | `skills/commit-style/SKILL.md:13` | 1 |
| No evidence that the new rules change an agent's output | Substantive | change as a whole (Item 6) | 6 |

I could not check the APM version or the `apm update` behaviour, because there is no APM reference in the repository and I may not use a browser or curl.
