# Final review: `d79c43d..HEAD` (4f69810)

**Claimed cases.** There is no separate task statement, so the claims come from the commit message of 4f69810. The change is a skill and its package metadata, with no code. I filled the form through the §2a analogues and did not run the drift script's code-member logic. It parses members, and this diff has none. I did run it over the range, and it printed nothing.

**Skill copies.** `apm-authoring/SKILL.md` is not in the skills directory I was given. Only `final-review`, `test-authoring`, and `english-developer-style` are there. I did not load the repository's own copy, as instructed. Its rules (*One canonical example per concern*, *Fix a bad output where the rule stops*) are therefore not applied. I cite `english-developer-style` §4 and §4a only by their names in the form.

**Checks not run.** `make check` and `make check-descriptions` need network through `uvx`, so I did not run them. I compared the version by hand: `1.4.0` appears in `apm.yml`, the package `apm.yml`, and `.claude-plugin/marketplace.json`. These agree with each other.

## Item 1: Comments consistent with the code and with each other

Analogue: every statement the changed files make about each other or about the skill's own sections.

- **Section references.** `§2, slot 2` at `SKILL.md:475`, `§7` at `:760`, `§5` for identifiers, and the checklist items all resolve.
- **Counts.** "Six slots" for the pull request description still holds. The changelog's "Five parts" still holds.
- **README.** The new bullets match the skill text.
- **Terms.** `translation` is defined in the sentence that introduces it (`:338`). The checklist reuses it. `lead-in` is an ordinary word, not a term. No coinage.

**Finding 1 (substantive): the symptom rule is missing from the pull request description's slot table.**
- *Where:* `SKILL.md:195`. The Why row still says "The problem, the symptom, the condition that reaches it".
- *Reader's mistake:* the audit and code-reading rule sits only in the commit body's slot 2 (`:81`, `:90-95`) and the changelog row (`:475`). The commit message says the drafts were of one pull request description, and a drafter of one reads the Why row. That row still asks for a symptom, which is what the rule forbids inventing.
- *Request:* add the clause to the Why row, or point it at §2 slot 2. The checklist item at `:803` is the only other route, and the commit message says drafters do not reach it.

**Finding 2 (substantive): the What-slot example breaks the example's own rule and the commit message's claim.**
- *Where:* the *After* at `SKILL.md:353-356` and the paragraph after it at `:357-359`.
- *First conflict:* the message says the What-slot example "no longer puts an outcome in prose". The After's first sentence says "a caller that runs before startup completes fails at once instead of opening the pool on demand". That is an outcome. The next paragraph then says the outcome belongs on its own line under "User-visible changes", so the example states the same fact twice.
- *Second conflict:* the sentence "with the pool open from startup it sends directly" is the `sendDirect` hunk restated. It fails the *Translation* check at `:826`.
- *Request:* drop the outcome clause from the After, and cut the "sends directly" clause so that only the reason remains.

**Finding 3 (taste): one short line.** `SKILL.md:461-464` wraps to a line that holds only "wanted. Leave". Reflow it.

## Item 2: Claimed cases covered

The claimed cases, taken from the commit message, and the section that handles each:

| Claim | Section |
| --- | --- |
| Slot 2 audit rule, with a bad and a good example | `:90-95` |
| Derived-consequence rule | `:97-101` |
| Changelog row for the audit case | `:475` |
| What-slot translation rule, with a bad and a good example | `:338-359` |
| §7 pointer | `:760` |
| The §2 "what changed that the diff does not show" wording | `:288` |
| Rejected alternatives stated as a fact about the merged code | `:370` |
| Open-question rule | `:458-465`, plus the Scope row at `:199` |
| Checklist items: Symptom, Alternatives, Discussion, Translation | `:803-838` |

- **Commands to run:** none added.
- **Hunks beyond the claim:** none. The version bumps are claimed by the 1.4.0 package change.
- **Unmeasured rule:** the "three of three" measurement at `:464` is attached to the open-question rule. The commit message says that rule's current wording was not re-run. The skill text reads as measured for the current wording. This is disclosed in the message but not in the skill. I file it as taste: qualify it as "an earlier wording".

## Item 3: Boundaries, partitions, and the negative control

Partitions the change claims: defect found by an audit, defect found by a code reading, defect with no symptom by construction, defect with an observed symptom. Open question answered by the code, kept for a maintainer, or dropped.

**Finding 4 (substantive): there is no control run.**
- The commit message reports drafts of one pull request, where the symptom was unknown, and a count of drafts that stated no failure. I found no draft for a defect with an observed symptom. I also found none for a pull request with no open question.
- Whether the new rules leave those outputs unchanged is unevidenced. Two of the added rules fire on inputs where they could do harm; see the table.
- *Request:* run one such draft for each rule and state the result.
- The research directory has no cases for this skill, as the message says.

Added instructions: 5.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:90` "Where reading the code or an audit found the defect, name what found it and end the sentence there" | An audit found the defect, and a log line or test failure was observed later | "An audit found this." The observed diagnostic is dropped | "only where no failure was observed" |
| `:475` changelog "the condition alone" | The same case in a changelog entry | A condition with no literal for the on-call reader to grep | "absent when a diagnostic was observed" |
| `:338` "a sentence the reviewer recovers from one hunk is translation" | A one-line threshold change (`5s` to `30s`) | The value sentence is deleted, and the What slot ends up empty | "except a value the decision depends on" |

The third row also conflicts with `:361` ("Keep a specific value where the decision depends on that value"). Both readings of the pair are plausible, so this is an ambiguity. It goes in the index as substantive, item 3 / item 1.

Not findings: `:97` (the derived-consequence rule ends itself with "traced to the point where a caller sees it"), `:458` (the open-question rule is bounded by "only a maintainer can settle").

## Item 3a: Level, placement, and the environment

none. The edits are in the files that hold each rule: `SKILL.md`, `README.md`, and the three version entries. The package has no file for the rules to be duplicated in. The instruction file `change-description-authoring.instructions.md` is a trigger only and carries no rule. I could not run the repository gate offline, as noted above.

## Item 4: Names by content, not by position

none. The new headings and cross-references use section numbers and names (`§2`, `§7`, "the What slot"). The checklist items are named by content (Symptom, Translation, Discussion).

## Item 5: The failure report

Analogue: what a rule tells the reader to look at, and whether each rule's detection reaches it.
- Symptom, Alternatives, Discussion, and Translation each have a checklist item that detects the rule.
- The Translation item ("delete each sentence of the What slot in turn") detects the rule only for the What slot. The rule at `:338` says "the same holds for the code" and has no scope beyond that. This is not a finding because §7 scopes it to a description's What slot.

## Item 6: What the writer says it verified

The commit message gives counts of blind drafts (two of two, five of ten, none of two, none of four). No draft or result file is in the repository, so a reviewer cannot re-grade them. The message is open that the open-question rule and the What-slot example were not re-run. It does not say that `make check`, `make check-descriptions`, or `final-review` was run, and `agent-packages/AGENTS.md` asks for all three before publishing. I have no evidence either way. Finding 2 shows the example was not applied to its own rule. Finding 4 covers the missing control.

## Item 7: Siblings of the change

- **Other places that carry the symptom rule.** The commit body slot 2 row and the changelog row were updated. The pull request Why row was not; this is Finding 1.
- **Packages and registrations.** The umbrella `apm.yml`, the marketplace JSON, and the package `apm.yml` agree. The consuming skills (`docs-page-authoring`, `english-developer-style`) mention the skill by name only, so no counts or rule text there are stale.
- **Rule files in the `.agents`, `.claude`, and `.cursor` trees.** Those hold the language-style skills and not this skill's text, so they need no edit.
- **Set sizes.** No new set member was added. "Six slots" and "Five parts" still hold.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The pull request Why row still asks for a symptom, so the audit rule never reaches a pull request drafter | Substantive | `SKILL.md:195` | 1 |
| The What-slot example states an outcome in prose and carries a hunk-translation clause | Substantive | `SKILL.md:353-359` | 1 |
| Reflow the short line "wanted. Leave" | Taste | `SKILL.md:461-464` | 1 |
| The "three of three" measure covers an earlier wording of the open-question rule | Taste | `SKILL.md:464` | 2 |
| No control draft for an observed symptom or for a change with no open question | Substantive | commit message, `SKILL.md:90`, `:338` | 3 |
| The audit rule drops an observed diagnostic; the translation rule conflicts with the keep-a-value rule | Substantive | `SKILL.md:90`, `:338`, `:361`, `:475` | 3 |

The checks I could not do: the `apm-authoring` copy is absent, and `make check` and `make check-descriptions` need network.
