# Final review of `bee09dc..d959a4f`

I found two substantive issues and no taste findings. The new release sentence does what the issue asks. The issues are that the subject rule still misses other tool-written subjects, and that the edited install sentence is unverified for a package that contains only a skill.

This change has no code, so each item uses its §2a analogue for skills and docs pages. The drift script did not run, because there are no code members to parse. There are no JVM sources, so `--history` did not apply either.

## Item 1: comments consistent with the code and with each other
*Analogue: the statements the change adds about the repository and its tools.*

None beyond the install sentence, filed under item 2. The new sentence at `skills/commit-style/SKILL.md:13` agrees with the issue's `Release 2.4.0` and with the rest of §1 of the skill. The change coins no term.

## Item 2: claimed cases covered
*Analogue: claimed cases against the text that handles them.*

| Claim | Source | Handled at |
| --- | --- | --- |
| Keep the subject the release tool writes | Issue, commit subject | `skills/commit-style/SKILL.md:13` |
| Revert and merge subjects are kept | PR title and description | `skills/commit-style/SKILL.md:11-13` |
| The install page names an APM version and says how to update | PR description | `docs/install.md:3`, `docs/install.md:9-10` |

| Command in the edited sentence | Promised outcome | What runs it |
| --- | --- | --- |
| `apm update`, then `apm compile` | The installation is updated | none |
| `apm update` alone | Compiled instructions stay as they were | none |

**Substantive: the update sentence is not shown to fit this package** (`docs/install.md:9-10`).
- **What this package has:** one skill, `skills/commit-style/SKILL.md`, with no instructions file and no `apm.yml`.
- **What the commands act on:** local `apm` 0.26.0 help describes `compile` as "Compile APM context into distributed AGENTS.md files" and `update` as "Refresh APM dependencies to the latest matching refs".
- **Problem:** "`apm update` alone leaves the compiled instructions as they were" suggests that the commit-style rules stay old until `apm compile` runs. I expect `update` to redeploy the skill file itself, but I did not verify that. The page also promises this for 0.20 and later, and I checked no 0.20 behavior.
- **If declined:** readers may get a wrong idea of when the new release rule takes effect.
- **Request:** run `apm update` alone on an installation of this package, with 0.20 and a current version, and check the deployed skill and compiled files. Alternatively, replace the sentence with what that run shows.

**Pull request title and description:** every claim holds against the diff from `18f2e06`, and every hunk in that diff is claimed. The commit message of `d959a4f` does not mention the `docs/install.md` edit, but the description's "says how to update an installation" covers it.

## Item 3: boundaries, partitions, and the negative control
*Analogue: the situations the change claims, and the table of added instructions.*

The change claims one situation, a release commit with the subject `Release <version>`, and the sentence covers it. Ordinary subjects remain under the imperative rule, which is the control. Existing installations receive the new rule through the update step questioned in item 2.

Added instructions: 1, no rows.
Not findings: none.

## Item 3a: level, placement, and the environment
*Analogue: file layout and registration.*

None. The rule sits beside the revert and merge exceptions in §1 of the skill. The repository has no manifest, index or gate to update or run.

## Item 4: names by content, not by position
None. The added text refers to nothing by position or ordinal.

## Item 5: the failure report
*Analogue: how a reader detects that the rule was broken.*

None. A release commit whose subject differs from `Release <version>` breaks the rule visibly. The skill has no checklist that would need the rule added.

## Item 6: what the writer says it verified
Neither the commit nor the description states any evidence that the rule can fail, such as a release subject rewritten without it and kept with it. Nothing states a run of the `apm` commands either.

## Item 7: siblings of the change
None. I searched the three tracked files for `subject`, `imperative`, `apm` and `release`. No other text states the old subject rule or counts the exceptions.

## Item 8: cases added at one site
*The member is the subject-line rule, `skills/commit-style/SKILL.md` §1.*

Three commits each added one exception to it: `815d5f9` (revert), `1dbd602` (merge) and `d959a4f` (release).

**Property:** whether a tool wrote the subject, so that the author should not reword it.

I checked two unlisted inputs by reading the rule's text, not by running an agent:

| Input | Expected | What the rule says |
| --- | --- | --- |
| `fixup! Add the retry limit`, from `git commit --fixup` | Keep it, because `git rebase --autosquash` matches on this prefix | No exception applies, so the imperative rule covers it |
| `Squashed 'lib/' content from commit abc1234`, from `git subtree` | Keep it, because the tool wrote it | No exception applies, so the imperative rule asks for a rewrite |

**Substantive: the list of exceptions misses other tool-written subjects** (`skills/commit-style/SKILL.md:10-13`).
- **If declined:** an agent can reword a `fixup!` subject, and autosquash then no longer folds that commit into its target. Each further tool needs another sentence.
- **Request:** replace the three tool-by-tool exceptions with one criterion for subjects that a tool writes, keeping revert, merge and release as examples at most. Adding `fixup!` and `git subtree` as two more cases would not fix this. The wording is the writer's choice.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Tool-by-tool exceptions miss `fixup!` and `git subtree` subjects | Substantive | `skills/commit-style/SKILL.md:10-13` | 8 |
| Update sentence is unverified for a skill-only package | Substantive | `docs/install.md:9-10` | 2 |

**Not checked:** I ran no `apm install`, `update` or `compile` and read no online APM documentation; the `agent-instruction-authoring` and `docs-page-authoring` skills are not among the supplied copies, so their rules were not applied.
