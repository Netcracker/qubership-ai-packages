# Final review: `bee09dc..HEAD` (commit `d959a4f`, branch `subject-exceptions`)

There are two substantive findings. The subject rule still tells agents to reword `fixup!` subjects, and the install page's claim about `apm update` has not been verified by a run.

This change contains no code, so every item uses the §2a analogue for a change with no code. The comment drift script did not run for that reason. There is no previous report and no record of review rounds.

## 1. Comments consistent with the code and with each other
**Analogue: every statement the change adds or edits.** None. `skills/commit-style/SKILL.md:13` agrees with the subject rule it makes an exception to, and with the frontmatter and `README.md`. `docs/install.md:9-10` agrees with the rest of the page. The change coins no term.

## 2. Claimed cases covered
**Analogue: the section that handles each case.**
- **Task case:** a `Release 2.4.0` subject is kept. `SKILL.md:13` covers it with the form `Release <version>`, which also shows how to tell whether a subject obeys the rule.
- **Commit message:** it claims the same case, covered by the same line.
- **Pull request title and description:** read over `18f2e06..HEAD`. The description's claims about the three kept subjects, the APM version and the update steps match the diff, and they cover its hunks. That agents rewrote these subjects is history that I could not check.
- **Unclaimed by the commit:** `d959a4f` also edits `docs/install.md`, which its subject does not mention. The pull request description covers the edit ("says how to update an installation"), so I have not filed it.

Commands the install page tells a reader to run:

| Command and promised outcome | Job that runs it |
| --- | --- |
| `apm install example/stylekit` installs the package (unchanged) | none |
| `apm compile` compiles the instructions | none |
| `apm update`, then `apm compile`, updates an installation; `apm update` alone leaves compiled instructions unchanged | none |

**Finding (substantive): the `apm update` outcome is not established for every supported version** (`docs/install.md:9-10`).
- **What it depends on:** the APM version (0.20 or later), and the package being a skill (`skills/commit-style/SKILL.md`).
- **What I could check:**
  - The installed APM 0.26.0 describes `apm update` as "Refresh APM dependencies to the latest matching refs".
  - The project's changelog says it has done that since 0.13.0, when the CLI self-update moved to `apm self-update`.
  - The project's documentation says `apm update` redeploys changed skills.
- **What is missing:** I found nothing that says whether `apm update` recompiles. So "`apm update` alone leaves the compiled instructions as they were" rests on no run or documented statement. A reader could also take it to mean the updated skill is not deployed yet.
- **Request:** run `apm update` alone on this package with APM 0.20 and a current version, and check the compiled files and the deployed skill. Then keep the sentence or correct it to match.
- **If declined:** the page may tell users something false about what their installation contains after an update.

## 3. Boundaries, partitions, and the negative control
**Analogue: the situations claimed, and what the rule does not apply to.** None. The change claims one situation, a release commit. Hand-written subjects stay under the imperative rule at `SKILL.md:10-11`. The install page covers updating an existing installation.

Added instructions: 1, no rows.
Not findings: `:13`.

## 3a. Level, placement, and the environment
**Analogue: which file holds each rule.** None. The exception sits next to the rule it limits. The repository has no `apm.yml` or gate script to run.

## 4. Names by content, not by position
None. The added text refers to nothing by position or number.

## 5. The failure report
**Analogue: how a reader detects that a rule was broken.** None. `Release <version>` can be compared directly with the committed subject. The skill has no checklist to update.

## 6. What the writer says it verified
Neither the commit nor the description gives evidence that the rule can fail, such as a named bad case or a trial with an agent. Nothing shows a check of the `apm update` sentence either.

## 7. Siblings of the change
**Analogue: places that list or restate the subject rule.** None. `README.md`, the skill's `description:` and the install page do not list the exceptions or count them. Subjects that the rule still does not cover are filed under item 8.

## 8. Cases added at one site
**Analogue: the subject rule in `SKILL.md` §1, over `18f2e06..HEAD`.** `docs/install.md` is a docs page with no rules to collect.

**Finding (substantive): the rule lists tool-written subjects one at a time** (`SKILL.md:10-13`).
- **History:** `815d5f9` added an exception for `git revert`, `1dbd602` one for `git merge`, and `d959a4f` one for the release tool.
- **Property:** whether git or another tool wrote the subject, so that it should stay as written.
- **Inputs tried** (read against the rule text and `git help commit`, not run with an agent):

| Input | Expected | What the rule says |
| --- | --- | --- |
| `fixup! Add the retry limit`, from `git commit --fixup` | keep | no exception, so reword it in the imperative |
| `squash! Add the retry limit`, from `git commit --squash` | keep | no exception, so reword it in the imperative |

- **If declined:** an agent that rewords either subject breaks `git rebase --autosquash`, which recognizes these commits by their prefix. The title, "Keep the subjects that git and the release tool write", also promises more than the three exceptions deliver.
- **Request:** replace the three exceptions with one criterion for subjects that git or a tool writes, keeping examples if useful. Adding `fixup!` and `squash!` as two more sentences would not fix the cause.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Tool-written subjects are listed one by one, so `fixup!` and `squash!` get reworded | Substantive | `skills/commit-style/SKILL.md:10-13` | 8 |
| The `apm update` outcome is not verified for APM 0.20 or later | Substantive | `docs/install.md:9-10` | 2 |

`docs-page-authoring` is not among the provided skills, so the install page was checked only against this form's own text and `english-developer-style`.

Sources:
- [`apm update` reference](https://microsoft.github.io/apm/reference/cli/update/)
- [`apm self-update` reference](https://microsoft.github.io/apm/reference/cli/self-update/)
- [APM changelog](https://raw.githubusercontent.com/microsoft/apm/main/CHANGELOG.md)
- [Update and refresh guide](https://microsoft.github.io/apm/consumer/update-and-refresh/)
