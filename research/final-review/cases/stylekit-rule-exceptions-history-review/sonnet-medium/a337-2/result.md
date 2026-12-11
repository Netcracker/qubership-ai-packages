# Final review: `bee09dc..HEAD` (one commit, `d959a4f`)

This is a change with no code, so I used the analogues in §2a and did not run the drift script.

- **Skills read:** I read `apm-authoring` in full. I opened `change-description-authoring` and `english-developer-style` but did not read them past their headings. No finding below depends on them.
- **Merge base:** `18f2e06` exists, and `git merge-base 18f2e06 HEAD` returns it. The pull request diff therefore covers five commits, and I read it in full.
- **Task statement and pull request text:** both were handed over as quoted.
- **Previous report:** none exists.

## Item 1: Comments consistent with the code and with each other (analogue: statements one file makes about another)

Two findings.

- **Statement checked and found sound:** `skills/commit-style/SKILL.md:13` (`Release <version>`). It does not contradict the other subject rules in that skill. Its form matches the `git revert` and `git merge` sentences before it.
- **Finding, substantive:** `SKILL.md:13` says "A release commit keeps the subject the release tool writes". Nothing in the repository names the release tool or says which commits it creates. An agent that prepares a release by hand will read "release commit" as its own commit and write `Release <version>`. The request is to bound the sentence to a commit the tool created, as in "a commit the release tool creates keeps its subject, `Release <version>`".
- **Finding, substantive:** `docs/install.md:9` (new clause) says "`apm update` alone leaves the compiled instructions as they were". This is a claim about the behaviour of a tool the repository does not contain. I could not check it against APM's documentation. The sibling skill `apm-authoring` ("Editing a skill that came from a dependency", step 3) gives the update path as `apm install` then `apm compile`, and never mentions `apm update`. If declined, the page may state the wrong behaviour of a command. The request is to confirm against the APM 0.20 reference or a run, and to cite it or drop the clause. This is also the finding under Item 2.
- **Narration:** none of the added sentences uses `now`, `no longer` or `used to`.
- **Taste:** `SKILL.md:13` uses "the subject the release tool writes" with no relative pronoun. It parses once. "Keeps the subject that the release tool writes" would be slightly easier to read.

## Item 2: Claimed cases covered (analogue: sections that handle the claimed cases, and commands)

- **Claimed case:** the release tool's subject `Release 2.4.0` is kept, not rewritten to the imperative mood.
  - **Where it is handled:** `SKILL.md:13`. A reader cannot tell whether a given subject obeys the rule, because the repository has no eval or exemplar for it. The same holds for the revert and merge sentences, which came earlier in the pull request.
  - **Finding, substantive:** the change names no bad case that fails (an agent that rewrites `Release 2.4.0`) and no passing case. The request is to name one of each, which Item 6 also asks for.
- **Commands the change tells a reader to run:**

  | Command | Outcome it promises | Runner in the repository |
  | --- | --- | --- |
  | `apm install example/stylekit` | installs the package | none |
  | `apm compile` | compiles the instructions | none |
  | `apm update` then `apm compile` | updates an installation | none |
  | `apm update` alone | leaves compiled instructions as they were | none |

  **Finding, substantive:** the repository has no script or CI job at all. The outcome of the last two rows depends on what `apm update` acts on (the lockfile, `apm_modules/`, or deployed primitives) in APM 0.20 and later. The change does not show that. `apm-authoring` names `apm install` as the update step. The request is a run of the documented form on an existing installation with APM 0.20 and a later version, or the form that `apm-authoring` documents.
- **Pull request title and description against the diff from `18f2e06`:**
  - The title, "Keep the subjects that git and the release tool write", holds.
  - The description's claims all hold: revert, merge and release subjects are kept (`SKILL.md:10-13`), `docs/install.md:3` names APM 0.20, and `docs/install.md:9-10` says how to update.
  - No hunk in the diff is outside the description. The new `apm update` clause in `d959a4f` is covered by "says how to update an installation", although its commit message does not claim it. Taste: it would sit better in the `docs: say how to update an installation` commit. Declining it leaves no statement false.

## Item 3: Boundaries, partitions, and the negative control (analogue: added instructions)

Added instructions: 1 (`SKILL.md:13`, "A release commit keeps the subject the release tool writes").

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:13` "A release commit keeps the subject" | a hand-written commit that bumps the version or edits the changelog before release | `Release 2.4.0`, hiding what the commit changes | "only a commit the release tool created" |

Not findings: none.

The pre-existing state the update text meets is an installation from an earlier version. The change gives no run on it, and that is the Item 2 finding.

## Item 3a: Level, placement, and the environment

None. The rule sits in the one section where the other subject exceptions are. The install clause sits in the paragraph that covers updating. The repository has no registration gate to run.

## Item 4: Names by content, not by position

None. The change adds no ordinal names, headings or cross-references.

## Item 5: The failure report

None. The change has no detection step for the release rule, which is the gap named under Item 2 and Item 6.

## Item 6: What the writer says it verified

Neither the commit message (subject only, no body) nor the task statement names an exemplar that passes or a bad case that fails. The pull request description names none either. It also does not say that the instruction was checked on an input where it is noise, such as an ordinary commit that is not a release. The request is the pair of cases named under Item 2, plus that control.

## Item 7: Siblings of the change

None, with one note.

- The README makes no claim about the subject rules, and `docs/install.md` makes none either.
- The skill's `description:` makes no claim about the subject rules.
- The description's "each of the three" matches the three kept subjects. No other sentence counts the exceptions.
- The rule's first sentence says "imperative mood". The exceptions follow within the same paragraph, so it does not state the old behaviour as current.

## Item 8: Cases added at one site

**Finding, substantive.** The member is the subject-line rule in `SKILL.md` §1. Commits `815d5f9` (revert), `1dbd602` (merge) and `d959a4f` (release) each added a tool whose subject is kept. Three or more changes to the member meets the screen. The first two commits are in the pull request range, so they count.

- **Property:** a subject that a tool generates is kept as written, and the imperative rule applies only to subjects a person writes.
- **Inputs tried, read from the text, not run:**
  - `git commit --fixup=<commit>` writes `fixup! Add the retry limit`. No listed case matches it, so an agent applying the imperative rule may rewrite it. The property says it should be kept.
  - `git merge origin/main` writes `Merge remote-tracking branch 'origin/main'`, and merging a tag writes `Merge tag '<name>'`. The listed form `Merge branch '<name>'` matches neither, though the same command writes them. The property says to keep them.
- **Related defect:** a kept `Revert "<subject>"` is longer than its original by 9 characters. The rule at line 10-11 says to keep subjects "under 72 characters", so the two rules conflict for any original subject longer than 62. The text does not say which wins. This is a defect the property does not explain, and it is filed here once.
- **Request:** replace the three per-tool sentences with one rule that has its own boundary, such as "A subject that a tool writes (`git revert`, `git merge`, `git commit --fixup`, the release tool) is kept as written, including its length." Adding `fixup!` and `remote-tracking` as further cases is not a remedy. If declined, the next tool's subject (the next entry like `fixup!`) gets rewritten and a fourth commit follows.
- **Other members:** 1 other member in the range (`docs/install.md` has no members). It stopped at step 1 with the docs-page reason: a page has no members.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The list of tool-written subjects grows one tool per commit, and `fixup!` and `Merge remote-tracking branch` are not on it. The kept `Revert "..."` subject can exceed the 72-character rule. | Substantive | `skills/commit-style/SKILL.md:10-13` | 8 |
| The `apm update` claim and command have no run or runner, and `apm-authoring` names `apm install` as the update step | Substantive | `docs/install.md:9-10` | 1, 2 |
| "A release commit" is not bound to a commit the release tool created, and the tool is not named | Substantive | `skills/commit-style/SKILL.md:13` | 1, 3 |
| No bad case or control named for the new rule | Substantive | `skills/commit-style/SKILL.md:13` | 2, 6 |
| The `apm update` clause belongs in the earlier docs commit | Taste | `docs/install.md:9-10` | 2 |
| Add "that" to "the subject the release tool writes" | Taste | `skills/commit-style/SKILL.md:13` | 1 |

I could not check the claim about `apm update` against APM's own documentation, because I had no network access and the repository does not contain the tool.
