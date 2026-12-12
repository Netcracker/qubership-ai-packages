Progress note: I've read the diff, the cases and the skill text, so I'm writing the report now. The drift script was not run, because the change has no code and no members.

# Final review: `4f69810..86028c3`

**Inputs.** There is no separate task statement, so the claimed cases come from the commit message and the two case READMEs. The change has no code, so I used the §2a analogues for every item and did not run `comment-drift.py`. `apm-authoring` is not in the skills directory I was given (only `final-review`, `english-developer-style` and `test-authoring`), so I could not cite its rules. I did not load another copy. There is no previous report.

## Item 1: Comments consistent with the code and with each other (analogue: statements one file makes about another)

**1a. Stale quoted rule name, substantive.**
- `research/.../pgjdbc-4367-breaks/README.md:8` and `pgjdbc-4392-no-break/README.md:7` quote the rule as "A break leads the description where the next release from the target branch promises compatibility".
- The heading in `SKILL.md:234` reads "A break leads the description unless the next release from the target branch is a major".
- The two differ in substance. "Promises compatibility" is not "is not a major", and the skill's unknown-release arm is not in the quoted form at all.
- A reader who greps the skill for the quoted string finds nothing (`git grep 'promises compatibility'` hits only the READMEs).
- Request: quote the real heading in both READMEs.

**1b. Effort claim contradicts, substantive.**
- The commit message says the cases ran "on Opus and Haiku (effort high)".
- `pgjdbc-4367-breaks/README.md` says "Haiku ran at effort `high`; Opus at the session's default".
- `pgjdbc-4392-no-break/README.md` says only "Haiku at effort `high`".
- Request: make the commit message match the README, or record the Opus effort.

**1c. "The trailer decides" is ambiguous, substantive (`SKILL.md:247-248`).**
- "Where a release tool bumps the major on a `BREAKING CHANGE:` trailer or a `!` (§5), the trailer decides, and it is written whatever the description does."
- "Decides" has no stated object. It can mean that the trailer makes the next release a major, so the breaks no longer lead. It can also mean that the trailer is written whatever the lead does.
- The first reading is circular: a patch-targeted break would write the trailer and drop its own lead. The second reading is probably the intended one.
- Request: state it in two sentences, for example "The trailer is written whether or not the description leads with the break. Its presence does not make the release a major for this rule." Or state the opposite, if that is what is meant.

**1d. Slot order contradiction, substantive (`SKILL.md:192` against `:198` and `:253-254`).**
- Line 192 says "Six slots, in order".
- Line 198 puts slot 3's breaks "ahead of slot 1", and lines 253-254 say the Why slot follows the breaks.
- A reader following the table order gets a different description from one following the new paragraph.
- Request: say in line 192 that the order holds except for the break lead of the rule below.

**1e. Dense sentence, substantive (`SKILL.md:86-87`).**
- "A description that §4 rule 5 copies into the body and that leads with its breaks (§2, pull request description) puts the problem right after them."
- It is a stacked relative with a pronoun dropped, and it sits in front of "Slot 1 opens the body", which says the opposite until the reader gets to the end.
- Request: "Slot 1 opens the body. Where §4 rule 5 copies a description that leads with breaks into the body, the body opens with the breaks and slot 1 follows them."
- The checklist line (the one edited near `:831`) has the same shape and needs the same repair.

**1f. Coined terms, none found.**
- "Break" and "lead" have a source: the base already says "Breaks first" in slot 3, and the field word is "breaking change".
- `BREAKING CHANGE:` and "major" are the field's words.

**1g. Count and name check.** I checked the version bump to 1.5.0 in `marketplace.json`, root `apm.yml`, and the package `apm.yml`. All three agree, and the other 1.4.0 hits belong to other packages. The package `README.md` bullet matches the skill. The research README adds a `cases/` line to its file list and a closing paragraph. Both are true.

## Item 2: Claimed cases covered

| Claim (source) | Covering evidence |
| --- | --- |
| Description leads with breaks, patch target (commit message) | `pgjdbc-4367-breaks` check 1; opus `result.md`, `result-2.md`; haiku `result.md`, `result-2.md` |
| Result shape marked as a break | check 2; same four runs |
| Extended failure moved out of Scope | check 3; 3 of 4 runs; opus `result-2.md` fails |
| Fix stays out of the lead, literals kept | checks 4 and 6 |
| Negative control grows no section | `pgjdbc-4392-no-break` checks 1 to 3; four runs |
| Commit body keeps problem first, breaks as the first `User-visible:` lines (commit message, `SKILL.md:258`) | none |
| Squash copies the description and the lead stays (commit message, `:259-261`) | none (the prompt says squash is 3 of 40 commits, but the case asks only for a pull request description) |
| Release read from version file, milestone, or branch name; unknown release leads | none. Only a version file (`gradle.properties` 42.7.14, no milestone) is exercised. |
| Major release keeps breaks first in slot 3 (`:254`) | none |

**2a. Claimed behaviors with no case, substantive.**
- The commit-body arm, the squash arm, the major-release arm and the unknown-release arm are all stated as rules and have no case.
- A rule with no way to detect it is a claimed case with no test.
- Request: add a case for each, or narrow the commit message to "patch release read from a version file".

**2b. Unclaimed hunks.** None found. The version bumps, the package README line and the research README lines are covered by the commit message or are part of the change's own output.

**Commands.** The change adds no command to run. The `git archive` command in the case README is a recipe for running the cases. I did not execute it, and no script or CI job runs it.

**2c. Uncited run claims, taste.**
- The READMEs report results from runs whose transcripts are partly not stored: "Earlier Opus runs of two drafts of the rule are summarized in the case README, not stored".
- The summary ("the first version left `grant insert` in Scope in both runs") has no files.
- The commit message states this plainly, so I'm not asking for it.

## Item 3: Boundaries, partitions, and the negative control

**Table of added instructions.** I counted 8 added or widened instructions. Rows are for the ones that fail on an input the artifact names.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:259-260` "Where nothing says which release it is, the breaks lead" | a stacked pull request into a feature branch, which `:200` names | a break lead for a reviewer who is not deciding whether it ships in a release | "only where the target branch is one a release is cut from" |
| `:263-264` "`Breaking changes` heading, after at most a short paragraph that says which code breaks" | a break whose line is one sentence | a heading over a single line, plus a paragraph that repeats that line | "only where the break lines number more than one, or where they need the paragraph" |

Not findings: `:234-241` (the definition of a break, which has its own "failure that now succeeds is a fix" limit), `:243-246` (limited to a non-major), `:258-261` (commit body, ended by "problem first"), `:831-833` and `:849-852` (the checklist lines restate the rule they sit under).

**3a. Partitions of the rule, substantive (follows from 2a).**
- The control case is one partition, "patch release, no break".
- The partitions that would turn the result are:
  - patch target with a break (covered);
  - major target with a break;
  - unknown release with a break;
  - non-patch minor release.
- The negative control for "breaks lead unless major" is the major-release case, and it is missing. That is the case where leading with a break would do harm.

**3b. Sample size, taste.** Two runs per cell and one model baseline each. The README states "the sentence moves the case most of the time and not always" in its own words, so the claim matches the evidence.

**3c. Pre-existing state.** The skill is installed over 1.4.0. Descriptions already written under 1.4.0 keep slot 3 order, and the skill makes no claim about them. Nothing to ask here.

**3d. Fix to a rule that failed.** The break rule failed on `grant insert` in two of the three drafts, and the README records what the drafts did. The rule is stated from the case (a failure extended to inputs that worked before). I'm not asking for more here.

## Item 3a: Level, placement, and the environment

- Layout: the case directories follow `result.md`, `result-2.md`, `skill-tree` per model, with `baseline/` where one exists. The control has no baseline. That is consistent with its stated purpose.
- The `skill-tree` ids match the repository. The with-rule runs cite `47980534…`, which equals `HEAD:agent-packages/change-description-authoring/.apm/skills/change-description-authoring`. The baselines cite `1f020ce5…`, which equals the base commit's tree. The control runs use the with-rule tree.
- The case README says the drafting agent reads `english-developer-style` "from `agent-packages/english-us-developer-style`". That directory exists, and `english-developer-style` also exists beside it. The README does not say which copy's tree the runs used, and no tree id is recorded for it, so it can't be reproduced exactly.
- I did not run the repository's own gate, because I could not find one that applies offline.

**3e. Style copy not pinned, taste.** The runs could differ by style skill version. Record its tree id in `skill-tree` or the README.

## Item 4: Names by content, not by position

None. The cases are named by content (`pgjdbc-4367-breaks`, `pgjdbc-4392-no-break`). Checks are numbered 1 to 6, but the table headers repeat their content ("Lead (1)"), and the README text says "Checks 1 to 3 are the rule under test", which is an ordinal that goes stale on insertion. This is churn, so not reported.

## Item 5: The failure report

Analogue: the detection of each rule.
- Checks 1 to 3 of the break case detect the rule, but check 5 ("No break line is repeated in the Why slot or in a later outcome list") has no matching row for the control.
- Check 2 of the control ("no sentence saying that nothing breaks") detects a weaker property than the rule's "no empty heading", but a sentence of compatibility would be equally empty, so it is not a mismatch.
- Findings: none.

## Item 6: What the writer says it verified

- Red run: stated. The baseline runs on the base tree fail checks 1 to 3, and the README reports them by name.
- Bad case with noise: the control covers it. The README reports word counts (241, 251, 256, 249 against the draft's 209) and no added section.
- A rewrite check: the rule was reworded after review. The README states that the committed version was run (two Haiku runs and two Opus runs). I did not rerun them.
- I did not check whether the case prompts and results were truncated.

## Item 7: Siblings of the change

- The set of places that enumerate the package: marketplace entry, root `apm.yml` entry, package `apm.yml`. All three are bumped to 1.5.0. The description in the marketplace and in `apm.yml` is unchanged and still true.
- The skill's own cross-references: `§4 rule 5` (exists at `:637`), `§5` (trailers, `:706`), `§7` (when to write nothing). All three resolve.
- The sibling sentences that describe the order of the description:
  - the heading at `:192`, reported in 1d;
  - the "Problem" checklist line, which was updated;
  - the commit-body slot 1 text at `:86`, which was updated;
  - the line near `:212` ("Slots 1 and 2 are the commit body's slots 1 to 3…") has no count of the order of breaks and is still true.
- No sentence still counts the slots as before.
- The package README was updated, and it is the one other place that describes the rule.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Case READMEs quote a rule name the skill does not carry | Substantive | `pgjdbc-4367-breaks/README.md:8`, `pgjdbc-4392-no-break/README.md:7` | 1 |
| Commit message says both models ran at effort high; the README says Opus ran at the default | Substantive | commit message; `pgjdbc-4367-breaks/README.md` (Running it) | 1 |
| "The trailer decides" has no object and can be read as circular | Substantive | `SKILL.md:247-248` | 1 |
| "Six slots, in order" contradicts the break lead that goes before slot 1 | Substantive | `SKILL.md:192`, `:198`, `:253-254` | 1 |
| Dense sentence about §4 rule 5 in slot 1, and the matching checklist line | Substantive | `SKILL.md:86-87`, checklist near `:831` | 1 |
| Commit-body, squash, major, and unknown-release arms have no case | Substantive | `SKILL.md:243-261`, commit message | 2 |
| No major-release control for "unless major" | Substantive | `research/.../cases/` | 3 |
| Stacked pull request: the unknown-release default fires where it helps no reader | Substantive (table row) | `SKILL.md:259-260` | 3 |
| Heading and paragraph over a single break line | Substantive (table row) | `SKILL.md:263-264` | 3 |
| Style skill copy used in the runs is not pinned | Taste | `pgjdbc-4367-breaks/README.md` (Running it) | 3a |

The only checks I could not do are the drift script (no code in the change) and a rerun of the case prompts, which I leave to the writer.
