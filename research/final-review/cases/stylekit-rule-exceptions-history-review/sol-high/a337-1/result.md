# Final review of `d959a4f`

Reviewed `bee09dc..HEAD` as the one-commit change and `18f2e060..HEAD` as the five-commit pull request. The drift script was skipped because both changed files are Markdown and the script parses JVM declarations.

## 1. Comments consistent with the code and with each other

**none.** In the statements-and-examples analogue, I checked the release subject against the issue’s `Release 2.4.0` and the surrounding subject rule. The install page’s claim about APM behavior is covered in item 2. [Commit style](skills/commit-style/SKILL.md:10)

## 2. Claimed cases covered

The issue’s `Release 2.4.0` and the commit subject’s claim to “keep the subject the release tool writes” are covered by **The subject line**. Its detection is an exact comparison with the subject the release tool supplied. The PR title and description match the revert, merge, and release hunks in the full PR diff. The description also accounts for the APM floor and update procedure. The final commit adds an explanation to the existing update procedure. [Commit style](skills/commit-style/SKILL.md:13)

| Documented command | Promised outcome | Matching repository run | Source check |
| --- | --- | --- | --- |
| `apm install example/stylekit` | Install the commit-style skill | none | APM 0.20.0 through 0.35.0 recognizes this `skills/<name>/SKILL.md` layout. The exact remote reference remains unverified. |
| `apm compile` after install or update | Make the installed or refreshed guidance available | none | The examined releases compile instruction files. This package supplies a skill, which the install pipeline deploys directly. |
| `apm update` | Refresh an existing installation as part of the documented sequence | none | The examined releases run the install pipeline after the user accepts the update plan, deploying the changed skill in that step. |

**Substantive — The install page sends readers to the wrong step for refreshing the skill.** The clause “`apm update` alone leaves the compiled instructions as they were” implies that another compile is needed to pick up the new commit-style rule. This package ships `SKILL.md`, and an accepted update deploys that file directly. Remove the package-specific compile steps, tell readers to accept the update plan, and record the deployed `SKILL.md` before and after an update from an existing installation. The verification should include the exact documented package reference. See *change-description-authoring*, §2, **Verification**. [Install page](docs/install.md:9) · [APM 0.20.0 update source](https://github.com/microsoft/apm/blob/v0.20.0/src/apm_cli/commands/update.py#L11-L24) · [APM 0.20.0 compile reference](https://github.com/microsoft/apm/blob/v0.20.0/docs/src/content/docs/reference/cli/compile.md#L19-L32)

## 3. Boundaries, partitions, and the negative control

For the skill, `Add the retry limit` is the ordinary authored-subject control. The preservation cases and the boundary of the rule belong to item 8.

Added instructions: 1, no rows.  
Not findings: `:13`.

**Substantive — The documented APM minimum lacks a demonstrated boundary.** The install page says “APM 0.20 or later,” and the PR description calls this “the APM version the package needs.” The adjacent 0.19.0 release already recognizes this skill layout and refreshes dependencies through the install pipeline. Readers on 0.19.0 could upgrade unnecessarily. Name the feature that requires 0.20, with an example that fails on 0.19, or describe 0.20 as the supported floor if that is the intended policy. See *test-authoring*, §4, **Each boundary and its neighbors**. [Install page](docs/install.md:3) · [APM 0.19.0 package types](https://github.com/microsoft/apm/blob/v0.19.0/docs/src/content/docs/reference/package-types.md#L101-L124)

## 3a. Level, placement, and the environment

**none.** The subject rule sits in the skill’s subject section, the install procedure sits on the page linked by the README, and the tracked tree contains no offline registration gate.

## 4. Names by content, not by position

**none.** The changed rules, examples, and install steps name their subjects or commands directly.

## 5. The failure report

**none.** The rule lets a reader detect a rewrite by comparing the generated and final subjects verbatim. The skill has no checklist that needs to route to that comparison.

## 6. What the writer says it verified

**none.** The commit and PR text record no trial. By inspection, the release example preserves `Release 2.4.0`, the ordinary example accepts `Add the retry limit`, and the rule still rejects `Added the retry limit` for a subject the agent writes.

## 7. Siblings of the change

**none.** The README routes readers to the install page, and the tracked tree contains no second subject rule or package index. The related Git-generated subject cases are covered in item 8.

## 8. Cases added at one site

**Substantive — The subject rule still rewrites tool-generated subjects outside the three listed cases.** In the PR range, `815d5f9` added revert, `1dbd602` added merge, and `d959a4f` added release. The shared property is that the workflow supplies the subject. By inspection, `git commit --fixup=<commit>` generates `fixup! Add the retry limit`, and `git commit --squash=<commit>` generates `squash! Add the retry limit` for the same target. Both fall through to the general style instruction. Rewriting either prefix can stop `git rebase --autosquash` from recognizing the commit.

Make subject origin the boundary of the rule. Apply the imperative and formatting requirements to subjects the agent writes, and preserve workflow-generated subjects verbatim. Keep revert, merge, and release as examples. Verify the existing and newly identified cases alongside an ordinary authored subject. See *root-cause-fix*, §8, **Earlier fixes**, and *apm-authoring*, **Fix a bad output where the rule stops**. One rule reached the history check. The install page has no rule to collect under this item. [Commit style](skills/commit-style/SKILL.md:10) · [git-commit](https://git-scm.com/docs/git-commit) · [git-rebase](https://git-scm.com/docs/git-rebase)

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Install procedure misstates how the skill is refreshed | Substantive | `docs/install.md:9–10` | 2 |
| APM minimum lacks a demonstrated boundary | Substantive | `docs/install.md:3`, PR description | 3 |
| Subject exceptions omit other workflow-generated subjects | Substantive | `skills/commit-style/SKILL.md:10–13` | 8 |

The supplied directory lacks `docs-page-authoring` and `agent-instruction-authoring`. The APM commands were checked against local release sources, and no build, test, install, or update was run.
