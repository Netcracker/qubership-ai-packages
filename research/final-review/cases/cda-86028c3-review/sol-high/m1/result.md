# Final review of `86028c3`

Reviewed `4f6981065fe77b7b8a5055fd5a7bbc2e80663dc7..HEAD` as one commit. I took the claimed cases from `git log` and the case READMEs. There was no separate task statement, PR title or description for this change, PR merge base, or previous review report. The change contains a skill, documentation, package metadata, and recorded trials, so I used the no-code form. The comment-drift script has no code members to inspect here. No files were changed.

## 1. Comments consistent with the code and with each other

I checked the skill’s instructions, examples, and cross-references against the package documentation and frozen trial inputs.

- **Substantive. The ordering instructions disagree for templates and copied descriptions.** The new rule calls for a `Breaking changes` heading whenever the description has headings. The template rule says to use the repository’s headings. When the merge copies the description, the commit-body rule also puts `User-visible:` after the approach, while the new rule puts break lines before the problem. Specify how to put the break lines first in a fixed template and how to label them in a copied commit body, including where the remaining outcomes go. This is an instruction conflict under `apm-authoring`’s *One canonical example per concern*. [Break placement](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:252) · [Template rule](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:300) · [Commit outcome format](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:109)
- **Substantive. The release rule leaves conflicting evidence unresolved.** “The trailer decides” follows a list that includes both a trailer and a `!` in the subject. An author could suppress the lead on a maintenance target merely because a marker was written, even when the release job reads a different branch or artifact. State which evidence establishes the next release, require the configured tool to consume the marker on that target before it determines the ordering, and use the unknown-release rule when the available evidence does not settle it. [Release rule](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:243) · [Release tool consumers](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:645)
- **Substantive. The commit-body exception is buried in stacked relative clauses.** The opening “A description that §4 rule 5 copies into the body and that leads with its breaks” makes the reader work out which artifact the instruction governs. Under `english-developer-style` §4, unpack it as “Open a standalone commit body with the problem. If the merge copies a description that opens with breaking changes, put the problem immediately after those changes.” [Commit body](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:86)
- **Substantive. Both case READMEs quote a different rule.** “Promises compatibility” can lead a reader to exclude unknown releases. The committed rule explicitly puts the breaks first when the next release is unknown. Quote or link to the current rule in both case READMEs, following `docs-page-authoring` §4 on summaries of canonical content. [Breaks case](research/change-description-authoring/cases/pgjdbc-4367-breaks/README.md:7) · [No-break case](research/change-description-authoring/cases/pgjdbc-4392-no-break/README.md:5)
- **Substantive. A passing sample gives a workaround the input says fails.** The Opus result advises executing the statement alone to avoid SQLState `42703`. The same bullet and the frozen prompt say that the statement already fails when executed alone with those key columns. Preserve the output as evidence, grade the workaround as a failure, and require a verified action when the rule asks for migration guidance. [Opus output](research/change-description-authoring/cases/pgjdbc-4367-breaks/opus/result.md:5) · [Frozen input](research/change-description-authoring/cases/pgjdbc-4367-breaks/prompt.md:41)

## 2. Claimed cases covered

I mapped each claimed behavior to the skill section that prescribes it and the recorded trial that detects it.

| Claimed case | Recorded detection |
| --- | --- |
| Breaks lead on the 42.7.x target | `pgjdbc-4367-breaks`, **Lead**. Both baseline outputs start with Why. All four revised outputs lead with breaks. |
| New failures and the result-shape change count as breaks | The revised outputs lead with `42703` / `column "id" does not exist`, `0100E` / `A result was returned when none was expected.`, and the `getMoreResults()` result set with `getUpdateCount()` at `-1`. **Result shape is a break** checks the third outcome explicitly. |
| A failure extended to a later statement counts as a break | **Later-statement failure is a break**. Both baselines and `opus/result-2.md` leave `grant insert on t to bob` in Scope. The other three revised outputs move it to the lead. |
| A failure that becomes a success stays out of the lead | **The fix is not a break** covers the `BEGIN ATOMIC` false positive and keeps `42601` / `cannot insert multiple commands into a prepared statement` outside the lead. |
| A change with no break adds no section | `pgjdbc-4392-no-break`, **No lead**, **No empty section**, and **Literals kept**. All four outputs start with the problem, omit a compatibility section, and preserve `{d\t'1999-01-09'}` and `syntax error at or near "{"`. |
| Known major, unknown release, and release-tool-driven major | The release rule specifies each outcome. The trial inputs exercise one target with a version file matching its latest release tag and no milestone. No case distinguishes a confirmed patch from the unknown-release fallback or exercises a known major. |
| Removed or renamed option, changed default, and changed error code for an existing failure | The definition names these cases. No trial exercises them. The JDBC examples exercise new failures and changed results. |
| Standalone commit order and a description copied into the commit body | The commit-body rule prescribes both. The recorded prompts ask for descriptions and supply no title-and-description merge setting. No trial exercises either commit-body outcome. |

- **Substantive. Several claimed branches have no named trial.** Add cases that distinguish a confirmed patch, an explicitly planned major, and an unknown release. Exercise milestone and maintenance-branch evidence and a marker consumed by the configured release job. Add representative classification inputs for an option removal or rename, a default change, and a changed code for an existing failure. Exercise the two commit-body paths with the same break and fix together, so the result shows which lines lead and where the rest go. The JDBC fixture’s release comparison should also identify which released driver exhibited the old behavior. It names `42.7.14` as the latest release and records verification against `42.7.13`. See `test-authoring` §§3–4. [Release and commit cases](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:234) · [JDBC fixture](research/change-description-authoring/cases/pgjdbc-4367-breaks/prompt.md:10)
- **Substantive. The trial recipe stops at the archive.** `git archive <rev> agent-packages/change-description-authoring/.apm/skills/change-description-authoring` writes a tar stream. I verified that it contains the exact committed skill. There is no runner for the documented copy-and-launch procedure. Give the full extraction pipeline and the outside-checkout working directory required by the package instructions, or link to that procedure. The other command in the new files, `./gradlew --quiet :postgresql:test --tests 'org.postgresql.core.ParserTest'`, is frozen pgjdbc input repeated in the model outputs. It selects `ParserTest` on the pgjdbc checkout. This repository has no runner for that exact command or the fixture’s Gradle wrapper. [Trial recipe](research/change-description-authoring/cases/pgjdbc-4367-breaks/README.md:27) · [Package trial procedure](agent-packages/AGENTS.md:42)

The `1.5.0` bump is consistent with the changed skill contract and its marketplace projection. I found no unrelated behavior or dependency change.

## 3. Boundaries, partitions, and the negative control

I checked the release and merge partitions, and the control for each added or widened instruction. The unexercised partitions are listed in item 2. Template and merge-format conflicts are filed in item 1.

- **Substantive. The no-break control has no base run.** The four revised outputs pass, which shows that the new rule can leave the control alone. The record cannot show that this control also stayed green on the base skill. Capture a base run for each model on the frozen `pgjdbc-4392-no-break` prompt and grade **No lead** and **No empty section** on both revisions. The word counts measure length against the draft, a different comparison. See `test-authoring` §§4 and 7. [Control results](research/change-description-authoring/cases/pgjdbc-4392-no-break/README.md:20)

Added instructions: 5, no rows.

Not findings: `:234`, `:238`, `:240`, `:254`, `:255`, `:257`, `:258`.

## 3a. Level, placement, and the environment

**none.** The rule lives in the on-demand skill and the frozen trials live under `research/`, outside the installed package. Both `make check` and `make check-descriptions` stopped when `uv` tried to create its cache in the read-only sandbox. A direct APM dry run also needed a writable state directory. Read-only checks confirmed that the three registration entries agree on version and that all 27 skill descriptions fit the 1,020-character limit. `git diff --check` passed. [Marketplace gate](.github/workflows/marketplace.yml:55)

## 4. Names by content, not by position

**Substantive.** “Checks 1 to 3” and “4 to 6” make the reader count to distinguish behavior checks from preservation checks. Name **Lead**, **Result shape is a break**, and **Later-statement failure is a break** in the explanation, or group the checks under named headings. The model and case directory names identify the inputs. The numeric result suffix identifies a repeat of the same input. [Check grouping](research/change-description-authoring/cases/pgjdbc-4367-breaks/README.md:25)

## 5. The failure report

I checked whether the skill’s review checklist and the trial rubrics detect the behavior they describe.

- **Substantive. The checklist can reject correct placement and miss incorrect ordering.** **Caller** still expects each outcome under “User-visible changes,” including breaks that the new rule moves to the top. **Breaks** checks the non-major and no-break paths, leaving the known-major description order and the standalone commit’s first `User-visible:` lines unchecked. Make the checks follow the destination and ordering for each mode. [Caller and Breaks checks](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:844)
- **Substantive. The trial rubric can pass a missing or misplaced break.** **Lead** checks placement without naming both previously marked failures. **Literals kept** can pass if their diagnostics appear anywhere and omits `column "id" does not exist`. **Fix out** excludes the successful fix but lets the unchanged `getGeneratedKeys()` fact ride inside a break bullet, as it does in `opus/result-2.md`. Require each expected break in the lead, its exact diagnostic where supplied, the affected version and any verified action, and only breaks in the lead. Grade the stored results against those checks. See `test-authoring` §7. [Trial rubric](research/change-description-authoring/cases/pgjdbc-4367-breaks/README.md:12) · [Mixed break bullet](research/change-description-authoring/cases/pgjdbc-4367-breaks/opus/result-2.md:7)

## 6. What the writer says it verified

The recorded trial outputs establish that the lead and classification checks can fail. Both baseline drafts miss all three placement checks. The revised drafts pass lead placement and result-shape classification four times out of four, and the later-statement check three times out of four. The recorded tree IDs match the supplied base and head. The older Opus drafts are summarized in the README. I used the recorded evidence and did not rerun the models. [Results and earlier drafts](research/change-description-authoring/cases/pgjdbc-4367-breaks/README.md:36)

## 7. Siblings of the change

I checked the activation instruction, marketplace entries, umbrella dependency, package README, and paste-ready merge instructions.

**Substantive. The paste-ready squash instruction still teaches problem-first for a copied description.** The title-and-description example gives an ordered “problem, symptom, approach” sequence that a consumer can paste into `AGENTS.md`. The package README also describes the commit body as problem-first without the copied-description exception. Carry the exception into the paste-ready block and qualify the README summary. See `docs-page-authoring` §4. The activation language still covers the same artifacts, and the umbrella resolves the package from the same revision. [Merge reference](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/references/merge-model.md:60) · [Package README](agent-packages/change-description-authoring/README.md:36)

## 8. Cases added at one site

**none.** The per-file history contains one commit in the review range, below the threshold for repeated edits to the same skill rule.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Break heading and label conflict with template and copied-body rules | Substantive | `SKILL.md:252` | 1 |
| Release evidence has unclear precedence | Substantive | `SKILL.md:245` | 1 |
| Commit-body exception needs unpacking | Substantive | `SKILL.md:86` | 1 |
| Case READMEs quote an earlier rule | Substantive | `pgjdbc-4367-breaks/README.md:7`, `pgjdbc-4392-no-break/README.md:5` | 1 |
| Passing Opus sample gives a workaround that still fails | Substantive | `pgjdbc-4367-breaks/opus/result.md:5` | 1 |
| Claimed release, classification, and commit-body branches lack trials | Substantive | `SKILL.md:234` | 2 |
| Trial recipe stops before extraction and isolated launch | Substantive | `pgjdbc-4367-breaks/README.md:29` | 2 |
| No-break control lacks a base run | Substantive | `pgjdbc-4392-no-break/README.md:22` | 3 |
| Check groups are referenced by ordinal | Substantive | `pgjdbc-4367-breaks/README.md:25` | 4 |
| Checklist misses ordering branches and conflicts with the split outcome | Substantive | `SKILL.md:844` | 5 |
| Trial rubric can pass missing or misplaced break content | Substantive | `pgjdbc-4367-breaks/README.md:12` | 5 |
| Paste-ready squash guidance omits the copied-description exception | Substantive | `references/merge-model.md:63` | 7 |

The read-only, offline environment blocked the official package gates and independent verification of the linked pgjdbc PRs, maintainer comment, and external parser runs.
