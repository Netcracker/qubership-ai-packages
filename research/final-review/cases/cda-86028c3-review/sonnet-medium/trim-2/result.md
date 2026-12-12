# Final review: `4f69810..86028c3`, `feat(change-description-authoring): lead the description with breaks unless the next release is a major`

**Inputs.** There is no task statement. The claimed cases come from the commit message, the two case READMEs and the skill text.

**Skills.** I loaded `english-developer-style` and `final-review` from the supplied directory. `apm-authoring` is not in that directory, and I was told to load no other copy. So its rules (*One canonical example per concern*, *Encode platform-specific knowledge, nothing else*, *Fix a bad output where the rule stops*) were not applied, and no finding cites them.

**Drift script.** I did not run it. The change has no code, so there are no members to parse. I used the analogues of §2a.

**Gate.** I ran no repository gate, because none runs offline here.

**Previous report.** None exists.

## Item 1: comments consistent with the code and with each other

*Analogue: statements one file makes about another, and counts.*

- **Finding 1 (substantive).** Both case READMEs quote the rule under test with the old wording. `pgjdbc-4367-breaks/README.md:8` and `pgjdbc-4392-no-break/README.md:7` say "A break leads the description where the next release from the target branch promises compatibility". The committed rule reads "A break leads the description unless the next release from the target branch is a major" (`SKILL.md:234`). The two conditions differ: "promises compatibility" excludes a minor release, while "unless major" includes one. A reader checking the case against the skill cannot find the quoted sentence. Request: quote the committed heading in both READMEs.
- **Finding 2 (substantive).** `SKILL.md:83` (§4 rule 5) is unchanged. It tells the reader to "shape it as §2's commit body". The commit body puts the problem first, and the new text at `:257-260` says that body "opens with its breaks and then its problem". A reader who follows rule 5 alone puts the problem first. The new paragraph contradicts it without saying so, and §4 is where the squash case is decided. Request: add the break-first exception to rule 5, with a pointer to §2.
- **Finding 3 (substantive, dense sentence).** `SKILL.md:88-90` is the added slot-1 sentence: "A description that §4 rule 5 copies into the body and that leads with its breaks (§2, pull request description) puts the problem right after them." It stacks two relative clauses with a parenthesis between them (`english-developer-style` §4, stacked relative). It sits in the commit-body section, where a reader of slot 1 does not expect description rules. Request: "Where §4 rule 5 copies a description that opens with its breaks into the body, slot 1 follows those breaks."
- **Finding 4 (substantive, mismatch with the commit message).** The commit message says the cases ran "on Opus and Haiku (effort high)". The 4367 README says "Haiku ran at effort `high`; Opus at the session's default", and the 4392 README says "Haiku at effort `high`". Request: correct the message, or record Opus's effort in both READMEs.
- Checked and consistent:
  - The 3-of-4 claim matches the README table: only `opus/result-2.md` leaves `grant insert` in Scope.
  - The run counts and word counts match `wc -w`.
  - The skill-tree ids match `git rev-parse HEAD:<skill dir>` (4798053…) for the rule runs and `HEAD~1` (1f020ce…) for the baselines.
  - §5 line 706 does hold the `BREAKING CHANGE:` / `!` row.
  - §7 does say there is no empty section.
  - `agent-packages/english-us-developer-style` exists.
- **Terms.** `Breaking changes` is the heading the skill introduces. `BREAKING CHANGE:` and the major version are the field's words (Conventional Commits, semver). `break` is defined at `SKILL.md:234-241`. No coinage.

## Item 2: claimed cases covered

*Analogue: the section or case that handles each claim.*

| Claim | Covered by |
| --- | --- |
| Break leads, target is a patch release | `pgjdbc-4367-breaks` checks 1 to 3, six runs |
| Result-shape change is a break | Check 2 |
| Extended failure leaves Scope | Check 3, 3 of 4 runs |
| A fix is not a break | Check 4 |
| No growth when nothing breaks | `pgjdbc-4392-no-break`, four runs |
| Next release is a major: breaks stay first in slot 3 | **none** |
| Nothing says which release it is: breaks lead | **none** |
| A `BREAKING CHANGE:` or `!` trailer decides, and is written anyway | **none** |
| Commit body: breaks are the first `User-visible:` lines, problem first | **none** |
| Rule 5 squash: the lead stays, body opens with breaks then problem | **none** |

- **Finding 5 (substantive).** The skill claims the major, unknown-release, trailer, commit-body and squash partitions, and no case exercises them. Both cases target `master` at 42.7.14, a patch release, and both produce a pull request description. The commit message's own case list names only these two cases, so it claims nothing for the others. The rule is the thing under test, so each of its branches owes a run. Request: add a case with a major target, plus a commit-body or squash case. Otherwise state in the case README that those branches are untested.
- **Commands.** The README's `git archive` line and the case prompt's `./gradlew … --tests 'org.postgresql.core.ParserTest'` are recipes. The gradle command belongs to the pgjdbc draft, which is the input rather than an instruction of this change. No other command is added.
- **Unclaimed hunks.** The version bumps (`1.4.0` to `1.5.0` in `apm.yml`, the package `apm.yml` and `marketplace.json`) are not in the commit message. `HEAD~1` bumps the same three files, so this is the repository's convention. I do not report it.

## Item 3: boundaries, partitions, negative control

*Analogue: partitions the change claims, and the control arm.*

- The negative control exists (`pgjdbc-4392-no-break`), with four runs that grow no section.
- The control has no baseline arm. It shows only that the rule does not fire, which is its purpose.
- The earlier-version state is the package upgrade from 1.4.0. Nothing in it is read from disk, so no pre-existing state applies.
- The missing partitions are filed as finding 5.
- Haiku drafts of the 4367 case also carry a `Generated with Claude Code` line. The README discloses this, so it is not a finding.

**Added instructions: 7, 1 row.** (The 7 are: lead the break; what counts as a break; a failure extended to earlier-working inputs is a break; read the release from the version file, milestone or branch name; lead when the release is unknown; the `Breaking changes` heading plus a short opening paragraph; commit body and squash handling.)

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:252-253` "after at most a short paragraph that says which code breaks" | one break, whose line already names the call | a paragraph that restates the break line | "only where the break lines do not name the code that breaks" |

Not findings: `:234-241`, `:243-250`, `:254-255`.

## Item 3a: level, placement, and the environment

*Analogue: which file each rule lives in, and registration.*

- The rule sits in §2 beside the slot table, with the checklist line in §8 and the README bullet. This matches the siblings.
- The registration entries (the two `apm.yml` files and `marketplace.json`) agree on `1.5.0`.
- I could not run the repository gate.
- None other.

## Item 4: names by content, not by position

None. The headings and cross-references added use content (`§4 rule 5`, `Breaking changes`, case names). `result-2.md` is an ordinal file name. It is a run index, and the table names the runs by path.

## Item 5: the failure report

*Analogue: every rule with a detection is reached by the checklist, and each detection checks the rule it is attached to.*

- The new §8 checklist line (`Breaks:`) covers the lead, the "slot 3 keeps only the other outcomes" requirement, and the no-lead control.
- Checks 1 to 3 of the case detect the lead, the result shape and the extended failure. These match the rule's parts.
- Not reached by the checklist: the "stated once" rule (case check 5). The skill says "Slot 3 keeps the other outcomes", but no checklist line asks whether a break is repeated. This is a taste point only, since §2 already says a fact stated in slot 3 is not restated in slot 2.

## Item 6: what the writer says it verified

The commit message states both arms: runs on `origin/main` fail checks 1 to 3, and runs with the rule pass them (3 of 4 on check 3). It also states the control. The earlier drafts of the rule are "summarized, not stored", which the message discloses. That is evidence the rule can fail. The gap is the untested branches in finding 5.

## Item 7: siblings of the change

- The sibling places that enumerate the rule are the PR slot table (updated), the commit-body slot 1 text (updated, finding 3), the §4 rule 5 text (**not** updated, finding 2), the §8 checklist (updated), the package README (updated), the research README (updated) and the version files (updated).
- The count of slots and "Six slots" are unchanged and still true.
- The `Before:/After:` example in §2 still shows Why first. It has no break, so it is consistent with the rule. I note it so nobody mistakes it for a contradiction.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. Both case READMEs quote the rule with its old wording ("promises compatibility") | Substantive | `cases/pgjdbc-4367-breaks/README.md:8`, `cases/pgjdbc-4392-no-break/README.md:7` | 1 |
| 2. §4 rule 5 still says "shape it as §2's commit body" and contradicts the new break-first body | Substantive | `SKILL.md:83` | 1 |
| 3. Slot-1 sentence stacks two relative clauses and a parenthesis | Substantive | `SKILL.md:88-90` | 1 |
| 4. The commit message says "effort high" for Opus and the READMEs say default | Substantive | commit message; `cases/pgjdbc-4367-breaks/README.md` ("Running it") | 1 |
| 5. The major, unknown-release, trailer, commit-body and squash branches have no case | Substantive | `SKILL.md:234-260` | 2 |

**Not done.** I did not load `apm-authoring`, because it is absent from the supplied skills directory. I did not run the drift script (no code), and I did not run any repository gate.
