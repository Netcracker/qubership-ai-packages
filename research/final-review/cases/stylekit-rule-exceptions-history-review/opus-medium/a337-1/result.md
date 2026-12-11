# Final review: `bee09dc..HEAD` (d959a4f, "commit-style: keep the subject the release tool writes")

This change has no code. It edits one skill (`skills/commit-style/SKILL.md`) and one docs page (`docs/install.md`), so I filled the form through the §2a analogues. I didn't run the drift script, because the change has no members for it to parse. I loaded `apm-authoring`, `english-developer-style`, `change-description-authoring`, `root-cause-fix` and `test-authoring`. Two owners aren't installed: `docs-page-authoring`, and `agent-instruction-authoring`, which `apm-authoring` cites. Where those apply, I filed only what the installed text states.

Inputs:
- **Task statement:** the issue as quoted.
- **Commit message:** subject only, no body.
- **Pull request:** title and description as quoted, merge base `18f2e06`. That base is in the repository, so the pull request diff is `18f2e06..d959a4f`.
- **Previous report:** none.

## Item 1: comments consistent with the code and with each other

Analogue: the statements the change adds or edits, and the statements it makes false.

**F1. Two rules ask for opposite things (substantive).**
- **Where:** `skills/commit-style/SKILL.md:11–13`. The text says "Keep it under 72 characters" and then "A revert commit keeps the subject `git revert` writes, `Revert "<subject>"`" (the merge sentence is the same).
- **The clash:** `git revert` adds 9 characters to the subject it reverts. A revert of a commit whose subject is 64 characters or longer is therefore over the limit. A merge of a long branch name can be over it too. One rule says keep the subject as written; the other says shorten it.
- **If declined:** an agent shortens or rewrites a generated subject that the next sentence told it to keep. That is the same outcome the issue reports.
- **Request:** say in the same sentence that a subject a tool writes is kept as written, the length limit included. The fix in F2 does this in one place.
- This text came from 815d5f9 and 1dbd602 in the same pull request, which is why it is in scope.

Wording: the sentence added at `:13` and the sentence added at `docs/install.md:9–10` each read in one pass. No over-compressed shape. Neither "the release tool" nor "compiled instructions" names a concept in more than one added sentence, so neither is a coinage. I re-read every sentence in both files after the change; nothing else became false.

## Item 2: claimed cases covered

**Cases claimed and where they are handled:**

| Claimed case | Source | Handled by |
| --- | --- | --- |
| A release commit `Release 2.4.0` keeps its subject | task statement, commit subject | `SKILL.md:13`, "`Release <version>`". The shape lets a reader tell whether a subject obeys the rule. |

**F3. A documented command with no run behind it (substantive).**
- **Where:** `docs/install.md:9–10`. The command is "run `apm update` and then `apm compile` again". This change edits it and adds the claim that "`apm update` alone leaves the compiled instructions as they were".
- **Promised outcome:** the installed package is updated to its newer version.
- **What runs it:** nothing. The repository has no script, build target or CI job.
- **What the outcome depends on:** what `apm update` acts on. That could be the installed dependencies, or the APM CLI itself. The page says it supports "APM 0.20 or later".
- **What I could not check:** I could not read the APM reference (no curl or browser), so I can't show which one it is for those versions. From memory, which I did not verify, `apm update` in microsoft/apm updates the CLI, and dependencies are updated with `apm deps update`. If that is right, the documented steps never update the package. The added sentence would then be true for the wrong reason.
- **Request:** run `apm update` and then `apm compile` on an existing stylekit installation, on APM 0.20 and on the current release, and record the output. Or replace the command with the one the APM reference gives for updating a dependency.

**The pull request:**
- **Title.** "Keep the subjects that git and the release tool write" holds over `18f2e06..d959a4f`.
- **Description, the first two sentences.** The three subjects (revert, merge, release) each have their sentence in `SKILL.md:11–13`.
- **Description, the last sentence.** The install page does name a version ("APM 0.20 or later") and does give update steps. Whether those steps work is F3.
- **Read the other way:** every hunk of the pull request diff is claimed by the title or the description. No other findings.

## Item 3: boundaries, partitions, and the negative control

- **Partitions.** The three claimed situations (revert, merge, release) each have a sentence.
- **Boundary.** The length boundary for kept subjects is F1.
- **Pre-existing state.** The update instructions act on an installation that an earlier version left behind. No run starts from that state; F3 asks for that run.
- **Added instructions:** 1, no rows.

Not findings: `:13`.

## Item 3a: level, placement, and the environment

None. The exception sits in the rule it amends (§1 *The subject line*), which is the right place. The repository has no gate to run. The sentence is specific to this organization, not generic Git knowledge.

## Item 4: names by content, not by position

None. The change adds no ordinal or positional reference.

## Item 5: the failure report

None. The skill has no checklist. The `Release <version>` shape is the detection, and it detects the rule it is attached to.

## Item 6: what the writer says it verified

The change states no evidence:
- The commit message has no body.
- The pull request description has no Verification text.
- Nothing names an agent output that rewrote `Release 2.4.0` before the change and kept it after.
- Nothing names an input where the new sentence is noise.

## Item 7: siblings of the change

None beyond F1 and F3. I searched for `release`, `imperative`, `72` and `compiled` at HEAD and at the base. The only hits are `SKILL.md:10–13`, `SKILL.md:17` (the body wrap, which is not affected) and `install.md:10`. `README.md` makes no claim about subjects. "Each of the three" in the description counts the set correctly.

## Item 8: cases added at one site

**F2. The skill adds one carve-out per tool instead of stating the rule (substantive).**
- **Rule:** the subject rule, `SKILL.md:10–13`.
- **Range:** `18f2e06..d959a4f`. Three commits each added a carve-out to the same decision, whether the imperative-mood rule applies:
  - 815d5f9, `git revert`
  - 1dbd602, `git merge`
  - d959a4f, the release tool
- **Property:** *a subject that a tool generated, not one the author wrote, is kept as the tool wrote it.*
- **Inputs I tried** (by reading the rule, nothing run):
  - **`git commit --fixup=<c>` writes `fixup! <subject>`.** It differs from the revert case only in which git command wrote the subject. The property says keep it, and `git rebase --autosquash` needs that exact prefix to work. No carve-out covers it, so the imperative rule applies and the agent rewrites the subject. The autosquash then breaks.
  - **`git commit --squash=<c>` writes `squash! <subject>`.** Same reasoning, same result: rewritten.
  - **A long `Revert "<subject>"`.** It conflicts with the 72-character limit, as F1 describes.
- **Request:** fix this as a recurring class (`root-cause-fix` §8, *Earlier fixes*): one sentence that states the property and replaces the three per-tool sentences, with the length limit included (`removes_cause`). Before adding it, read the earlier carve-outs as `apm-authoring` rule 4 asks. Adding fixup and squash as two more carve-outs is not a fix.

`docs/install.md` is a docs page and has no members, so it is `none` for this item.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F2: the subject rule adds a carve-out per tool; `fixup!`/`squash!` subjects still get rewritten | Substantive | `skills/commit-style/SKILL.md:10–13` | 8 |
| F1: "keeps the subject" conflicts with "under 72 characters" for a long revert or merge | Substantive | `skills/commit-style/SKILL.md:11–13` | 1 |
| F3: no run shows that `apm update` + `apm compile` updates an installation on APM 0.20+ | Substantive | `docs/install.md:9–10` | 2 |

I could not read the APM CLI reference (no curl or browser), so what `apm update` does in each supported version is unchecked.
