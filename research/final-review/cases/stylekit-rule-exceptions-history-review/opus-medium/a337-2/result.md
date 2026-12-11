Every item of the form is filled in; writing up the report now.

# Final review: `bee09dc..d959a4f` ("commit-style: keep the subject the release tool writes")

I treated this as a change with no code (§2a). Under each item I say which stand-in check I used in place of the code check. I loaded `change-description-authoring`, `english-developer-style`, `apm-authoring`, `root-cause-fix` and `test-authoring`. `docs-page-authoring`, which would cover `docs/install.md`, is not installed, so for that page the items report only what their own text states. There is no previous report. I ran the drift script over `bee09dc HEAD` and with `--history 18f2e06 HEAD`. It printed nothing both times because there are no members to parse in Markdown, so I collected the members by hand.

### Item 1: comments consistent with the code and with each other
*Stand-in: every statement the change adds or edits.*

None. I checked both added statements.
- `SKILL.md:13` ("A release commit keeps the subject the release tool writes, `Release <version>`") fits the imperative rule and the two earlier exceptions on lines 10–13.
- The clause added at `docs/install.md:9-10` agrees with the rest of the page and with `README.md`. Whether it is true of APM is filed under item 2.

Neither statement is over-compressed, and neither coins a term.

### Item 2: claimed cases covered
*Stand-in: the section that handles each case; commands are listed with their outcome.*

- **Task statement**, "keep the subject the release tool writes, `Release 2.4.0`": handled by `SKILL.md:13`.
- **Commit message** of d959a4f (subject only, no body): it claims the `SKILL.md` hunk.

**Finding A (substantive), command with no run.** `docs/install.md:9-10` is a line the change edits. It tells the reader to run `apm update`, then `apm compile`, to update an installation, and now adds that "`apm update` alone leaves the compiled instructions as they were."
- **What runs it:** nothing. The repository has no script, CI job or `apm.yml` that runs this command.
- **What the outcome depends on:** which object `apm update` acts on, in APM 0.20 and later. As I recall the APM CLI, `apm update` upgrades the CLI itself, and dependencies are updated through `apm deps update` or `apm install`. The `apm-authoring` skill (section *Editing a skill that came from a dependency*, step 3) gives the update as "bump the version in `apm.yml` and run `apm install` followed by `apm compile`". I could not check the APM reference here because I had no browser or curl, so nothing shows that the documented form updates stylekit.
- **Pre-existing state (item 3):** this is also the state item 3 asks about, an installation of an earlier version, and no run starts from it.
- **Request:** a run of `apm update && apm compile` on an installation of an older stylekit, under APM 0.20 and under the current APM, showing the package version before and after. Or replace the line with the form that runs.
- **If declined:** readers may follow an update procedure that leaves stylekit at the old version, and the page says nothing is wrong.

**Finding B (substantive), unclaimed hunk.** Reading the claims the other way:
- **What is unclaimed:** commit d959a4f, "commit-style: keep the subject the release tool writes", also adds a new factual sentence to `docs/install.md:9-10`, and its message does not claim it.
- **Request:** move the hunk into bee09dc ("docs: say how to update an installation"), which it belongs to, or add a sentence to d959a4f's message that claims it.
- **If declined:** under rebase and merge, `git blame` on the install page leads to a commit about commit-message subjects.

**The pull request.** I computed the diff from merge base `18f2e06` to `HEAD`.
- **Description:** each of its sentences holds against that diff. Every hunk in the diff is claimed by the title or the description: the `SKILL.md` exceptions, the APM version on line 3, and the update instructions on lines 9–10.

**Finding C (substantive), title.** The title, "Keep the subjects that git and the release tool write", claims every subject git writes. The diff keeps only two: the ones `git revert` and `git merge` write. Git also writes `fixup! <subject>`, `squash! <subject>` and `amend! <subject>` for `git commit --fixup`/`--squash`, and the diff keeps none of these.
- **Request:** "Keep the subjects that git revert, git merge, and the release tool write". If the fix for Finding E covers every subject a tool writes, the title becomes true as it stands.
- **If declined:** a reviewer reading the list of pull requests believes `fixup!` subjects are protected when they are not.

### Item 3: boundaries, partitions, and the negative control
*Stand-in: the situations the change claims, and the table of added instructions.*

The change claims one situation, a release commit, and that is the situation `SKILL.md:13` handles. The control is a subject that no tool wrote, and the imperative rule on line 10 still governs it. The install page's pre-existing state, an earlier installation, is filed under Finding A.

Added instructions: 1, no rows.

Not findings: `:13`.

### Item 3a: level, placement, and the environment
None. The exception sits in §1 "The subject line", next to its two siblings. The repository has no gate to run offline: there is no `apm.yml` and no CI configuration. No added sentence is generic tutorial text.

### Item 4: names by content, not by position
None. The added text uses no ordinals and no positional references.

### Item 5: the failure report
*Stand-in: whether a reader can tell if a text obeys the rule.*

None. A reader can tell whether a subject obeys the rule by matching it against `Release <version>`. The skill has no checklist that would need to reach it.

### Item 6: what the writer says it verified
Not stated. Neither the commit nor the pull request description names an example that passes the new rule or a bad case that fails it, such as an agent run on a `Release 2.4.0` commit before and after the change. They also show no input where the exception is noise, together with a check that the output there did not grow.

### Item 7: siblings of the change
- **Routing and description:** `README.md` and the `description:` front matter of `SKILL.md` describe the skill in general terms and list no exceptions, so neither needs the new one.
- **Old counts:** I searched for `both`, `two`, `three`, `imperative`, `revert`, `merge` and `release` across the tree. No sentence counts the exceptions as two, and the description's "Each of the three" is correct.
- **Rules in other files:** none of the change's rules amends a rule in another file.

None.

### Item 8: cases added at one site
*Stand-in: the subject rule as the member.*

**Range and screen.**
- **Range:** `18f2e06..d959a4f`.
- **`skills/commit-style/SKILL.md` §1:** three changes — 815d5f9 "keep the subject git revert writes", 1dbd602 "keep the subject git merge writes", and d959a4f "keep the subject the release tool writes". Each adds one exception to the same decision: whether the imperative rule applies to a subject.
- **`docs/install.md`:** a docs page, so it has no members (`none`).

**Finding E (substantive), recurring class.**
- **Property:** a subject that a tool wrote is kept as the tool wrote it. The imperative rule governs only subjects the agent composes. The PR title states this property.
- **Inputs tried**, by reading the text:
  1. `fixup! Add the retry limit`, written by `git commit --fixup`. `git rebase --autosquash` matches it by its subject.
  2. `Squashed 'vendor/lib/' content from commit 1a2b3c4`, written by `git subtree add --squash`.
- **Answer each gets:** neither matches any of the three listed patterns, and neither is in the imperative mood. Line 10 therefore applies, and an agent rewrites both subjects. For the fixup subject, the rewrite breaks autosquash.
- **What they bypass:** the cases added in 815d5f9, 1dbd602 and d959a4f.
- **Request:** fix the recurring class as `root-cause-fix` defines it in section *Earlier fixes*. One condition on the imperative rule should replace the three per-tool sentences, so that any subject a tool wrote is kept as written; the shape is the writer's choice. Adding `fixup!` as a fourth case is not a remedy.
- **If declined:** the next subject a tool writes will be the next defect report, and the fourth exception will join the list.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The subject rule lists three tool-written subjects; `fixup!` and `git subtree` subjects still get rewritten | Substantive | `skills/commit-style/SKILL.md:10-13` | 8 |
| `apm update` then `apm compile`, and the claim about `apm update` alone, have no run on an earlier installation under any APM version the page supports | Substantive | `docs/install.md:9-10` | 2 |
| d959a4f's message does not claim the `docs/install.md` hunk | Substantive | commit d959a4f, hunk `docs/install.md:9-10` | 2 |
| PR title claims every subject git writes is kept; the diff keeps only revert and merge | Substantive | PR title, "Keep the subjects that git and the release tool write" | 2 |

Two checks could not be done. I could not read the APM command reference to settle what `apm update` acts on, because no browser or curl was allowed. And the drift script does not parse Markdown, so it listed no members.
