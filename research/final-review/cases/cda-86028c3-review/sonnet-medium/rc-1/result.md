# Final review of `4f69810..HEAD` (86028c3)

**Inputs.** There is no separate task statement, so the claimed cases come from the commit message. This is a change with no code, so I used the §2a analogues and did not run the drift script, because there are no members to parse.

- **Skills loaded:** `english-developer-style`, `final-review`, and the `test-authoring` text only as needed.
- **Not loaded:** `apm-authoring` is not in the skills directory I was given. Its rules (*One canonical example per concern*, *Fix a bad output where the rule stops*) are therefore not cited. The one-canonical-example check is done by reading only.
- **Claimed cases:**
  1. Break lines lead the description unless the next release is a major.
  2. A break is defined by what code that works on the released version gets, with five named kinds.
  3. A break lead is used where nothing says which release it is.
  4. The commit body keeps the problem first, with the breaks as the first `User-visible:` lines.
  5. Where squash copies the description, the lead stays.
  6. A change with no break grows no section.
  7. `pgjdbc-4367-breaks`: four runs lead with the breaks, and three of four move `grant insert` out of Scope.
  8. `pgjdbc-4392-no-break`: no section in any run.

## Item 1: comments consistent with the code and with each other

Analogue used: every statement one changed file makes about another file, a section, or a count.

The cross-references check out. `§4 rule 5` (line 310), `§5` (the trailer table, line 706), `§7` and `§2` all exist and mean what the new text says. The version `1.5.0` is the same in `marketplace.json`, `apm.yml` and the package `apm.yml`. The package README bullet matches the rule.

**Findings:**

- **Stale rule name in both case READMEs (Substantive).** `pgjdbc-4367-breaks/README.md` and `pgjdbc-4392-no-break/README.md` quote the rule as "A break leads the description where the next release from the target branch promises compatibility". The 4367 README adds "in SKILL.md §2". The committed heading is "A break leads the description unless the next release from the target branch is a major". A reader searching for the quoted heading finds nothing. Request: quote the committed heading.
- **Run settings contradict each other (Substantive).** The commit message says Opus and Haiku both ran at effort high. The 4367 README says "Haiku ran at effort `high`; Opus at the session's default", and the 4392 README says only that Haiku ran at high. Request: say which is true and make the three texts agree.
- **Ambiguous trailer sentence (Substantive).** SKILL.md:247-249 says "Where a release tool bumps the major on a `BREAKING CHANGE:` trailer or a `!` (§5), the trailer decides, and it is written whatever the description does." The reader can't tell what "decides". It may mean the release is a major, so the breaks don't lead. It may also mean the breaks lead and the trailer is written regardless. The trailer is caused by this very change, so the first reading is circular. Request: unpack it into two sentences. One says whether such a tool makes the next release a major for this rule. The other says the trailer is required either way.
- **Dense sentence (Substantive, wording).** SKILL.md:86-88 reads "A description that §4 rule 5 copies into the body and that leads with its breaks (§2, pull request description) puts the problem right after them." It stacks relative clauses ("that … copies … and that leads") and puts two section references inside the sentence. It also follows directly after "Slot 1 opens the body", so a reader parses it twice. Request: "Where §4 rule 5 copies a pull request description into the commit body, and that description leads with its breaks (§2), slot 1 follows the breaks."
- **Sibling text now disagrees with the rule (Substantive).**
  - SKILL.md:197-198 and the paragraph "Breaks come first and add the version…" still say breaks come first *within slot 3*. The new text puts them ahead of slot 1. The new paragraph says "slot 3 keeps the other outcomes", while the row at line 198 says the break lines are slot 3 content that sits "ahead of slot 1".
  - Line 83, the commit slot 4 row, says nothing about breaks first. Only the paragraph placed in the pull request section does.
  - Request: say once, in the line-198 row, that the break lines of slot 3 are moved ahead of slot 1. Add "breaks first" to the line-83 row.
- **Unconfirmed prices (Substantive, minor).** The 4367 README's "$4 per million input tokens" for Opus and "$0.10" for Haiku are not sourced in the repository. I could not check them offline. Request: cite the price list, or drop the dollar figures and keep the token counts.
- **Coined noun (Taste).** "the lead" is used as a noun ("the lead stays", "neither the lead nor an empty heading", the case README's "Lead"). The base uses `lead` only as a verb or in "lead-in". "Breaks first" is the base's own phrase. I prefer "the breaks-first opening". Expect this to be declined.
- **Version file names the released version (Taste).** The rule says to read the next release from the version file. The case's own prompt shows the file naming the already-released `42.7.14`. A reader can take that as "the next release is 42.7.14". The "nothing says" fallback covers it, but the rule doesn't say that a version equal to the latest tag says nothing about the next release.

## Item 2: claimed cases covered

Analogue used: each claimed case mapped to the case or section that handles it.

| Claim | Covered by |
| --- | --- |
| Breaks lead, patch release | `pgjdbc-4367-breaks` checks 1-3 |
| Result shape is a break | check 2 |
| Extended failure is a break | check 3 |
| The fix is not a break | check 4 |
| No growth | check 5 |
| Literals kept | check 6 |
| No break, no section | `pgjdbc-4392-no-break` checks 1-3 |
| Release is a major | **none** |
| Release unknown | not named (see item 3) |
| Commit body keeps problem first, breaks as the first `User-visible:` lines | **none** |
| Squash copies the lead into the body | **none** |
| Trailer-tool sentence | **none** |

**Result tables checked against the stored files.**
- The word counts match the stored results (756/825/792, 758/779/784, 241/251/249/256).
- The Opus baseline and Opus `result-2` failures match.
- Haiku `result-2` has the `grant insert` line in the breaks.
- The tree id in `skill-tree` equals the skill tree at HEAD (`47980534`), and the baseline id equals the base tree (`1f020ce5`).

Findings are filed under item 3.

**Hunks beyond the claim.** The three version bumps (`marketplace.json`, `apm.yml`, the package `apm.yml`) are not named in the commit message. The previous two commits bump the same three files the same way, so I take it as repository convention and do not report it.

**Commands the change tells someone to run.** None. The `./gradlew … ParserTest` line sits inside the stored model outputs, as data, and is not an instruction of the change.

## Item 3: boundaries, partitions, and the negative control

Analogue used: the genres and modes the change claims, plus the control arm of its trials.

**Added instructions: 6, no rows.** The instructions are the lead rule, the break definition, the release-reading rule, the lead layout, the commit-body rule and the checklist line. I built an input that fires each one where its item helps no reader, and the artifact ends the instruction in every case.

Not findings: `:86` (a description that is not led), `:240-245` (a major, covered by the "unless" condition at `:234`), `:252-256` (no break, covered by "A change with no break has neither the lead nor an empty heading", `:256-257`).

**Findings:**

- **Untested partitions (Substantive).** Both cases use one target, a pgjdbc `master` whose version file names the already-released 42.7.14, with no milestone. That exercises the "nothing says" partition, and the case README calls it "a patch release". Three partitions the commit claims have no run:
  - A known major, where the breaks stay first in slot 3. This is the real negative control for the "unless a major" clause. `pgjdbc-4392` only controls "no break".
  - A known patch from a maintenance branch name or milestone.
  - The commit-body shape and the squash-copy case.

  Request: one case with a major target and a break (expected: Why first, breaks first in slot 3), and one with `Rebase and merge` or a commit-body target (expected: problem first, breaks as the first `User-visible:` lines).
- **The control was never run on the base (Taste).** `pgjdbc-4392` has no `origin/main` run, so "grows no section" is not shown to be a property of the rule rather than of the base. The checks can only fail where the rule adds text, so this is minor.
- **Stale content (no finding).** The case runs start from a fresh skill copy, and nothing in the change reads earlier state.

## Item 3a: level, placement, and the environment

Analogue used: which file each rule lives in, and whether the registration entries match.

The rule is in `change-description-authoring/SKILL.md`, beside the slots it modifies. The cases follow the `research/<package>/` layout and are listed in the research README's file index. The three registration entries match each other, and no gate was run (no network). **None.**

## Item 4: names by content, not by position

Analogue used: the change's own headings, cross-references, and case names.

The cases are named by content (`pgjdbc-4367-breaks`, `pgjdbc-4392-no-break`). The result files `result.md` and `result-2.md` are ordinals, but the README table names each run by path, so I do not report them. The review comment in the README's cost note reads "three versions of the rule" and describes them by content. **None.**

## Item 5: the failure report

Analogue used: whether each rule has a detection and the detection tests that rule.

- **Check 5 ("stated once") is weaker than its description (Substantive, minor).** It says no break line is repeated "in the Why slot or in a later outcome list". The README then scores `opus/result.md` as passing, though its Why slot restates the `RETURNING`-missing symptom of the first break and its Scope slot names `grant insert` again. The check's wording admits a partial restatement the rule ("a fact stated in slot 3 is not restated in slot 2") forbids. Request: either define a restatement (the same line or the same literal) or tighten the check.
- The other checks (1 to 4, 6) detect the property named.

## Item 6: what the writer says it verified

Analogue used: an exemplar that passes and a bad case that fails, both named.

**Present.** One baseline run per model on `origin/main`, with the base tree id stored, fails checks 1 to 3, so the checks can fail. The rule's own worked example in SKILL.md (the controller example at lines 265-291) has no break and still opens with Why, so the rewrite does not make the example fail.

**Missing.** No run checks that the rewrite after review (the committed wording) keeps the earlier two Opus drafts' results. The README gives their summary and says they are not stored. That is stated, so it is not a finding.

## Item 7: siblings of the change

Analogue used: the places that enumerate or route to the artifact.

The package README, the research README index, the research README prose and the three version entries are all updated. A search for the old set size ("both", "two slots") finds no count that the change leaves stale.

**Finding (sibling prose).** SKILL.md:815 and :842 (checklist lines "breaks first") are unchanged, and the new "Breaks" line follows them. The checklist, the table and the paragraph together state three orders. This is the same inconsistency as the item 1 sibling finding, so it is not filed again.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Both case READMEs quote a rule heading that no longer exists, and the 4367 README cites it as `SKILL.md §2` | Substantive | `cases/pgjdbc-4367-breaks/README.md:5-7`, `cases/pgjdbc-4392-no-break/README.md:5-7` | 1 |
| Effort setting for Opus differs between commit message and READMEs | Substantive | `cases/pgjdbc-4367-breaks/README.md` ("Running it") | 1 |
| Trailer sentence can be read two ways, one circular | Substantive | `SKILL.md:247-249` | 1 |
| Dense sentence on a description that leads with its breaks | Substantive | `SKILL.md:86-88` | 1 |
| Row at 198, slot 3 text, and commit slot 4 row disagree on where the breaks go | Substantive | `SKILL.md:83`, `:198`, `:240-257` | 1 |
| Token prices have no source | Substantive | `cases/pgjdbc-4367-breaks/README.md` ("Cost") | 1 |
| "the lead" used as a noun | Taste | `SKILL.md:256`, `:259` | 1 |
| A version equal to the last release says nothing about the next one; the rule doesn't say so | Taste | `SKILL.md:244-246` | 1 |
| No run for a known major, a known patch, the commit-body shape, or the squash copy | Substantive | `cases/` | 3 |
| No base run for the control case | Taste | `cases/pgjdbc-4392-no-break/` | 3 |
| Check 5 admits a partial restatement that the rule forbids | Substantive | `cases/pgjdbc-4367-breaks/README.md` (checks) | 5 |

**Could not be done.** `apm-authoring` is not in the skills directory, so its rules are not cited. The drift script was not run, because the change has no code. The token prices could not be checked offline.
