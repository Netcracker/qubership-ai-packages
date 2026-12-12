# Final review: `4f69810..HEAD` (86028c3, one commit)

**Task statement:** none was handed over. The claimed cases come from the commit message, the two case READMEs and the skill text, and item 2 is answered from those alone.

**Skills loaded:** `english-developer-style` and `final-review`, from the given directory. `apm-authoring` is not in that directory (it holds only `final-review`, `test-authoring` and `english-developer-style`), and I did not load another copy. So its rules, *One canonical example per concern* among them, were not applied. I did not need `test-authoring` §4, because this change fixes no code bug.

**Analogues:** this change has no code (§2a). `comment-drift.py` ran and listed no members, because the files are Markdown and YAML. Under every item, "comments" means statements one file makes about another.

## Comments consistent with the code and with each other

Checked: section references (§2, §4 rule 5, §5, §7), the version `1.5.0` in four places, the new README bullet, the case READMEs against their results, and the skill-tree ids. The version bump agrees in `apm.yml`, `agent-packages/change-description-authoring/apm.yml`, `marketplace.json` and the package README. The `skill-tree` ids match `git rev-parse HEAD:<skill dir>` for the rule runs and `4f69810:<skill dir>` for the baselines. Word counts, the check tables and the "3 of 4" claim match the stored results. The section references resolve.

The findings:

1. **The case READMEs quote a rule heading that does not exist.**
   - `pgjdbc-4367-breaks/README.md` and `pgjdbc-4392-no-break/README.md` quote "A break leads the description where the next release from the target branch promises compatibility".
   - `SKILL.md` carries "A break leads the description unless the next release from the target branch is a major" (`SKILL.md:234`).
   - The negative control's reason depends on that quote, and a reader cannot grep it. The two sentences also differ in meaning: the second does not say what happens when nothing says which release it is.
   - Request: quote the committed heading, or name the section.
2. **The commit message and the case README disagree on Opus's effort.**
   - The commit message says "on Opus and Haiku (effort high)".
   - `pgjdbc-4367-breaks/README.md` says "Haiku ran at effort `high`; Opus at the session's default".
   - `pgjdbc-4392-no-break/README.md` says only that Haiku ran at effort `high`.
   - One of these is false, and the reader cannot tell which. Request: state Opus's effort once, from the run, in the commit message and in both READMEs.
3. **A sentence a reader has to parse twice.** `SKILL.md:~247`: "Where a release tool bumps the major on a `BREAKING CHANGE:` trailer or a `!` (§5), the trailer decides, and it is written whatever the description does."
   - "Decides" has no object. It could mean the trailer settles whether the release is a major, so the lead is dropped. It could also mean the lead stays and the trailer is written regardless.
   - Under the first reading, a break written with the trailer always makes the release a major, so no break ever leads in such a repository. That contradicts the rule it sits in.
   - Request: the unpacked sentence, such as "Where the repository's release tool takes the major from the trailer, treat the release as a major only if this change's own trailer would make it one, and write the trailer either way". The author has to choose which behavior is intended.
4. **The body-order sentences conflict.**
   - `SKILL.md` says the commit body keeps its order, "problem first".
   - It also says that a description that leads with breaks and becomes the body "opens with its breaks and then its problem".
   - The first is qualified by "where §4 rule 5…" only in the second sentence. The line-86 edit, the checklist line and `SKILL.md:~207` ("they *are* the commit body, and slot 3 is written there as `User-visible:` lines") still describe the old order.
   - The lead sits under a `Breaking changes` heading at the top of a copied body. The text never says it carries the `User-visible:` label that R4 and R5 search for (line ~128 puts the labels after slot 3). A squashed body can then have its breaks unreachable by label.
   - Request: state in one place whether the lead's lines carry `User-visible:` in a copied body, and align lines 86, 207 and 128 with it.

Other checks: no change narrates itself in the new skill text (no "now", "no longer" or "used to" in the rule). The `now fails` and `now returns` phrases are in the case results, which are stored data. I read the added terms (`lead`, `break`, `Breaking changes`) against the base. `Breaking changes` and `break` are the field's words, and `**Breaking:**` is in the base. `lead` is used as the plain verb, so I did not count it as a term.

## Claimed cases covered

Claims, with their test:

| Claim | Case |
| --- | --- |
| Break leads, in a patch release | `pgjdbc-4367-breaks` check 1 |
| Result-shape change is a break | check 2 |
| Extended failure is a break | check 3 |
| The fix is not a break | check 4 |
| A change with no break grows no section | `pgjdbc-4392-no-break` checks 1 and 2 |
| Literals are kept | checks 6 and 3 |
| Next release is a major, so the breaks stay first in slot 3 | none |
| Nothing says which release it is, so the breaks lead | none |
| Release read from a milestone or a maintenance-branch name | none |
| Commit body keeps the problem first | none |
| A copied description body keeps the lead | none |

Both prompts hand the agent `gradle.properties` with `42.7.14` and "no milestone", which is only the version-file route. The first four rows are covered by named results. The last five are claims with no case (substantive; see the findings below).

Command lines: the change adds none. The case READMEs show a `git archive <rev> …` form for how the drafting agent gets the skill. No script or CI job runs it, and no outcome depends on it, so there is nothing to compare.

Claims read the other way: every hunk is named in the commit message. The version bumps (`1.4.0` to `1.5.0`) follow from the skill change. The `cases/` line in the research README and its dated paragraph describe the added cases. Nothing unclaimed.

## Boundaries, partitions, and the negative control

- **Negative control:** present. `pgjdbc-4392-no-break` shows no lead and no empty section in four runs, and `opus/baseline` and `haiku/baseline` show the base failing check 1. The commit message says the control ran only with the rule (no baseline), which is acceptable because it is a negative control.
- **Missing partitions** (substantive). The rule has three branches: patch (tested), major, and unknown. There is no break-in-a-major case, and no break-with-no-version-signal case. The commit message and the rule both claim those two behaviors. Request: run the 4367 draft with a prompt whose `gradle.properties` says a major (for example `43.0.0-SNAPSHOT`), and one with no release signal, and record whether the lead appears and whether the breaks stay first in slot 3.
- **Sampling:** the base-versus-rule comparison has one baseline run per model. The commit and the README both say so, so this is not a finding.
- **State left by an earlier version:** the skill is read afresh, and an installed `1.4.0` is replaced. Nothing to test.
- **Added instructions:** 6, no rows. Inputs tried: a change with no break (the lead and heading end it, `SKILL.md:~255`); a break in a major (ends it by condition); a fix that now succeeds (ends it, "is a fix, not a break"); the `Not changed:` and non-observable case (no break, so no lead); a description with no headings (the rule says "where the description has headings"); a commit body that is not copied from a description (rule 5 condition).

  Not findings: `SKILL.md:~236`, `~239`, `~247`, `~252`, `~255`, `~258`.

## Level, placement, and the environment

- The layout follows the sibling `agent-packages` and the other `research/<skill>/cases` entries. The research README documents `cases/`.
- The super-linter exclusion regex covers `prompt.md`, `result*.md` and `baseline/result.md`. The new READMEs have no line over 120 characters. The over-length lines I saw are existing tables in `SKILL.md`.
- The rule is placed inside §2 *Pull request description*, which is where a reader looks for the slots.
- The new rule's text (about 28 lines) is platform-specific knowledge, not tutorial text. The repository's own gate (`apm` and markdownlint) cannot run offline here, and I did not run it.

## Names by content, not by position

none. The two case directories are named by content (`pgjdbc-4367-breaks`, `pgjdbc-4392-no-break`). The results are `result` and `result-2`, which is an ordinal, but the README table names each run by path and says what each shows, so I did not list this. The skill text says "slot 3" and "slot 4", which are the existing slot names, not new ordinals.

## The failure report

- Every rule has a detection. Checks 1 to 3 detect the rule, and checks 4 to 6 guard against the rule costing other facts (stated in the README). `pgjdbc-4392-no-break` check 2 detects "no empty section".
- Check 5 ("stated once") has no failing run, so I cannot tell whether it can fail. This is a weaker property than the rule and is not a finding, because the README says it is a guard.
- Each run's cell in the README table says which check fails and where, as a readable report.

## What the writer says it verified

- The commit message states the evidence: baseline runs on `origin/main` fail checks 1 to 3, and the rule runs pass them. The README table lists every cell, and I checked that the stored results agree for the checks I re-read (the `Breaking changes` headings, the `grant insert` line placement, the literals, the `Generated with Claude Code` lines).
- Two of the four rule runs still fail or only partly meet the rule (`opus/result-2.md` leaves `grant insert` in Scope). The README states that.
- A rewrite check: the rule was reworded after review. The README states the reworded version was run (the tree id in `skill-tree` is HEAD's), so the rewrite was applied again.
- For an instruction added after a bad output, the bad case includes an input where the item is noise. The 4392 control does this: four runs, no growth of any section (241 to 256 words against a 209-word draft). That growth is not explained, but the README reports it.

## Siblings of the change

- The places that route to or enumerate the skill: the package README (updated, with the new bullet), the `marketplace.json` entry, `apm.yml` at the root, the package `apm.yml`, and `instructions/change-description-authoring.instructions.md`. The instruction file describes only when to load the skill, so it needs no change. The skill's own frontmatter `description` lists what the skill governs, and "the slots of a commit body and a description" still covers the new lead. `apm.lock.yaml` has no entry for this package.
- The package's `description` and the `marketplace.json` description are unchanged and still true.
- No sentence counts a set that grew. I searched the skill for "six slots", "five slots" and "both" after the edit. "Six slots" (description) and "Five slots" (commit body) still hold, because the lead adds no slot. I found no other count.
- Sibling artifacts in the skill: §3 *The changelog entry* has "breaking changes are marked in place and sorted first within their category", which is consistent. §7a and §7b, which edit and compare existing descriptions, say nothing about moving a lead. A rewrite of an existing description that already has the breaks in slot 3 is the case the rule is for, so §7a deserves a pointer (taste, not requested).

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Case READMEs quote a rule heading ("promises compatibility") that `SKILL.md` does not carry | Substantive | `research/change-description-authoring/cases/pgjdbc-4367-breaks/README.md` (intro), `pgjdbc-4392-no-break/README.md` (intro) | 1 |
| Commit message says Opus ran at effort high, the case README says the session default; the control README names only Haiku's effort | Substantive | commit message; `pgjdbc-4367-breaks/README.md` "Running it" | 1 |
| "The trailer decides" has no object and reads two ways | Substantive | `SKILL.md:~247` | 1 |
| Body order sentences conflict, and the lead's `User-visible:` label is unstated | Substantive | `SKILL.md:86`, `~128`, `~207`, `~257` | 1 |
| No run for the major branch or the no-signal branch of the rule | Substantive | `cases/` (both READMEs) | 2, 3 |
| A pointer from §7a (editing an existing description) to the lead rule | Taste | `SKILL.md:~795` | 7 |

I could not do three things. I did not load `apm-authoring`, because it is absent from the given skills directory. I did not run the repository's offline gate (markdownlint and `apm` checks), and I did not read the full text of every stored result, only the checks in the tables.
