# Final review: `d79c43d..HEAD` (4f69810)

**Inputs.**
- There is no separate task statement. The claimed cases come from the commit message of 4f69810, as the skill allows.
- This is a change with no code (§2a): it edits a skill, a README, and version metadata. The drift script has nothing to parse, so I did not run it.
- I loaded `final-review` and read the other skills as needed. The `apm-authoring` copy is missing from the skills directory I was given (only `english-developer-style`, `final-review`, and `test-authoring` are there). I checked the "skill or instruction file" analogues from the form's own text instead.
- I did not run the repository gate (`make check`). It needs `uvx` and the network. I checked the version alignment by grep.

## Item 1: comments consistent with the code and with each other (analogue: statements the changed files make about each other)

Version and metadata:
- `apm.yml`, the package `apm.yml`, and `marketplace.json:291` all say 1.4.0. The other 1.4.0 hits in the grep belong to different packages.
- The marketplace description matches the `apm.yml` description.

Cross-references:
- The new text points to §2, §3, §5, and §4 rule 5, and all of them exist (`SKILL.md:62`, `:503`, `:662`, `:526`).
- The claim at `:347` that identifiers are searched for by string, per §5, matches §5's heading.

**Finding A (substantive).** `SKILL.md:81` and `:93-96` are consistent with each other, but the slot-2 rules and the checklist disagree with the "stated absence" wording left in the file.
- The slot-2 skip cell now says "for a defect an audit … found, the body names what found it".
- Line 94 says "neither is the absence of one", and then line 96 ends "a stated absence does not [look like an omission]".
- A reader taking the sentence on line 96 literally, for an audit-found defect, would write "no failure observed".
- The commit message says exactly this reading made five of ten drafts state that none was seen.
- Line 96 is only true of the by-construction case.
- Request: scope line 96 to "a defect with no symptom by construction". The first clause of that sentence already carries that scope, but the sentence is long. Split it, or write "there, a stated absence does not".
- I rate this substantive but borderline, because the sentence does carry the scope in its first clause.

**Finding B (substantive, rule vs. its own example).** `SKILL.md:339-359`, the new translation rule, and the *After* example.
- The rule says a sentence the reviewer recovers from one hunk (`Y now calls Z`) is translation "even under a lead-in that states a reason".
- The *After* keeps "QueryExecutor.execute used sendWithRetry only to reopen a closed pool; with the pool open from startup it sends directly". The hunk shows "it sends directly", so the clause is the pattern the rule forbids.
- What the diff does not show is the reason: `sendWithRetry` existed only to reopen the pool.
- The Translation checklist item ("delete each sentence in turn; where the diff still says it, leave it deleted") would delete the second sentence's tail.
- Request: end the sentence at the reason, "QueryExecutor.execute used sendWithRetry only to reopen a closed pool, which is now open from startup". Or add the clause that keeps the example from teaching what the rule bans.

**Finding C (substantive, a sentence a reader parses twice).** `SKILL.md:355-358`.
- "The removed `ensureOpen()` calls are gone from the text: the diff shows them, and the first sentence says why they are no longer needed" is a sentence about what the example leaves out.
- It reads as an example followed by a note on what not to copy, and `apm-authoring` has a rule against that. I could not open that copy, so I state it from the final-review text (§2a), which cites the same rule.
- It also says "the first sentence", but the sentence that gives the reason is the second one. In the *After*, the first sentence states the startup behavior and the second gives the reason for `sendWithRetry`.
- Request: fix the ordinal and fold the explanation into the rule, or delete the sentence.

**Terms the change introduces.**
- "Translation" and "derived" are used as terms.
- "Translation" is defined at its first use (`:339`, by the example "`X is removed` …"), and the checklist item uses the same word.
- "Derived" is defined where it is used (`:98-100`).
- No coinage found.

**Narration check.**
- Line 458 has "the code shows the break, and not whether the break is wanted". Fine.
- No "now" or "no longer" narrates the change in the new text. The text I did find, "now gets" at `:358`, describes the example's behavior.

## Item 2: claimed cases covered (analogue: sections that handle each claim)

Claims from the commit message and their sections:
- **Slot 2 audit and symptom rule:** `:81`, `:90-100`, checklist Symptom `:824-827`, changelog row 3 `:475`. Covered.
- **What-slot translation:** `:339-359`, checklist Translation `:826`, §7 pointer `:763`. Covered.
- **Rejected alternatives as a fact about merged code:** `:369-372`, checklist Alternatives. Covered.
- **Open questions:** `:458-466`, the Scope slot cell `:199`, checklist Discussion. Covered.
- **"Bad and good example on slot 2 and What":** both are present. The slot 2 example (`:93-94`) and the What example (`:349-356`) are there.

Commands: none are added.

Reading the claims the other way:
- The "what changed that the diff does not show" edit at `:288` and the README bullet are claimed in the commit message ("§2 asks for …").
- The version bumps are claimed by the `feat` type.
- No unclaimed hunk found.

**Finding D (substantive, claim not true).** The commit message says "This skill has no cases under research/, so none were re-run."
- `research/change-description-authoring/` exists, but it holds the research pipeline (prompts and results). It has no cases.
- The README there says it is "the audit trail" and the skill "is written in a later session".
- So the claim holds in the sense of cases. It is a statement about the repository, not about whether a drift gate is run.
- Taste at most. I leave it as a note, not a finding.

## Item 3: boundaries, partitions, and the negative control (analogue: genres/situations, and the table of added instructions)

The change claims four situations:
- a symptom rule for audit-found defects
- a What-slot translation rule
- an alternatives rule
- an open-question rule

The commit message names its evidence: "fifteen blind Opus drafts", with counts per rule. It also states what was not re-run: "the current open-question rule and the What-slot example … were not re-run." That is the partition with no evidence for the final wording, and it is named, so it is not a finding by itself.

**Added instructions: 7** (slot-2 audit sentence; derived-consequence rule; translation rule with identifier exception; alternatives mechanism rule; open-question rule; Scope cell addition; checklist items counted with their rules).

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:90-92` "name what found it and end the sentence there" | a defect found by an audit that also produced a reproducer and a log line | one sentence "An audit found this", dropping the observed diagnostic that slot 2 requires | "only where no symptom was observed" |
| `:98-100` derived consequence "earns a sentence only after it is traced" | a one-line fix where the symptom is already reported in the issue | a traced and marked-as-derived sentence beside a symptom the issue states | "only where no observation of the symptom exists" |
| `:339-359` "a sentence recovered from one hunk is translation" | a change with a one-hunk diff, where the What slot is the only prose | the What slot is deleted, leaving a description with no approach | "only where the description has more than one hunk"; the exception for identifiers does not cover this |
| `:458-466` question "answered, kept open, or left out" | a description where the issue discussion has no open question | nothing; the instruction does not fire | already ended by "A question the issue or the review left open" (`:458`) |

Not findings: `:369-372`, `:458`.

The first row is the item-3 finding. Slot 2 now says that for an audit-found defect the sentence "ends there". If the audit also produced an observed diagnostic (a stack trace in the issue, say), then slot 2's "the diagnostic, quoted as a literal" and "end the sentence there" conflict. That is a conflict between two rules on the same input, so it goes under Item 1 as **Finding E (substantive)**.
- Request: add a condition: "where the audit's report carries an observed diagnostic, quote it; the sentence ends at what found the defect only where nothing was observed".
- It also bears on the changelog row 3 change at `:475` ("the condition alone"), which has the same problem. The row is the on-call reader's grep target, and removing a quoted diagnostic that exists is a loss.

The third row (translation rule on a one-hunk change) is a partition the commit does not claim evidence for. Substantive: the rule's checklist item says "delete each sentence … where the diff still says it, leave it deleted", and a one-hunk change would lose the whole What slot. The request is the clause "keep the sentence that states the reason; delete only the edit".

## Item 3a: level, placement, and the environment

- Layout is consistent with the sibling packages: the same files changed as in the previous version bumps (d79c43d, 51b35c9). The package README, `apm.yml` pair, and marketplace entry all moved together.
- The gate (`make check`, `apm pack --check-versions --check-clean`) needs network and `uvx`. I did not run it. By grep, the three version sites agree, which is what the gate checks.
- `tests/` has no test for this skill, so there is nothing to place.
- No finding.

## Item 4: names by content, not by position

- Line 358 says "the first sentence says why". That is an ordinal, and it is wrong (Finding C above).
- The checklist items cite sections by number (§2, §3), which is the file's convention and not a position inside the change.
- No other finding.

## Item 5: the failure report (analogue: each rule has a detection)

- The Symptom item checks the new rules: "quoted from an observation, or traced and marked as derived", "does the sentence end at what found it".
- The Translation item checks the translation rule.
- The Alternatives and Discussion items check the other two.
- The identifier exception (`:342-347`) has no checklist detection, so a draft that names a public identifier twice, or omits one, is not caught. Taste: add "is each public identifier named once?" to the Translation item.
- Every detection detects its own rule, except the Translation item, which detects "the diff still says it". That is weaker than the rule's own wording ("a sentence the reviewer recovers from one hunk"). A sentence that needs two hunks to recover passes. That is the behavior the rule means, so no finding.

## Item 6: what the writer says it verified

The commit message states the evidence:
- Counts over fifteen blind drafts for each rule, with the wording versions.
- The versions that did not run: "the current open-question rule and the What-slot example … were not re-run".
- It admits "hunk translation dropped but persists in about one draft in two".

What is missing:
- The example `:349-356` was not run, as the message says. It also fails the rule it illustrates (Finding B), which a run would have shown.
- There is no negative control: no input where the added rule is noise and the output did not grow (§2a). For example, a description with no audit and no open question, checked for added sentences. The Discussion and Symptom items add a question to every draft's checklist. Substantive: no run shows the output did not grow on a change where none of the four situations applies. Request: one blind draft of such a change, with its word count against the previous version of the skill.

## Item 7: siblings of the change

- **Set members.** No package or skill is added, so no index entry is owed. `apm.yml` and `marketplace.json` already carry the new version.
- **Other places that state the old rule.**
  - Searched for "absence", "no symptom", "observable symptom", and "open question" in the skill. The only remaining statement is the one in Finding A.
  - The §7a edit section and §7b comparison section (`:766-797`) still say "defend every absence in words". That is about facts, not symptoms, so it is not affected.
  - The commit-body path under §4 rule 5 (`:281`) says the description takes the body's shape. The open-question rule names the Scope slot, and a commit body has no Scope slot. So for a description that §4 rule 5 makes a commit body, there is no place to keep the maintainer question. Substantive (**Finding F**). Request: one clause in the open-question rule: "in a commit body, the closing paragraph".
- **Counts.** No sentence in the skill counts the slots or checklist items, so there is no stale count. The README's new bullet mentions three rules and the skill adds four. Taste: the README bullet merges the symptom and discussion rules into one sentence, which is fine.
- **Sibling skills.** `english-developer-style` refers to this skill only as the owner of commit and pull request text, and `docs-page-authoring` refers to it for the changelog entry. Neither restates the changed rules.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "A stated absence does not" reads as permission to write "no failure seen" for an audit-found defect | Substantive | `SKILL.md:93-96` | 1 |
| The *After* example keeps a hunk-recoverable clause ("it sends directly") that the translation rule bans | Substantive | `SKILL.md:349-356` | 1 |
| Sentence on what the example omits says "first sentence" for the second, and reads as a note on what not to copy | Substantive | `SKILL.md:358-360` | 1, 4 |
| "End the sentence there" conflicts with "quote the diagnostic" where the audit produced an observed one; same in the changelog row | Substantive | `SKILL.md:81`, `:90-92`, `:475` | 1 |
| Translation rule on a one-hunk change would delete the whole What slot | Substantive | `SKILL.md:339-347`, `:826` | 3 |
| No run on a change where none of the four rules applies (noise control) | Substantive | commit message | 6 |
| Open-question rule names the Scope slot, which a commit body (§4 rule 5) does not have | Substantive | `SKILL.md:458-466` | 7 |
| Identifier exception has no checklist detection | Taste | `SKILL.md:826` | 5 |

I could not do three checks: I did not run the repository gate (`make check` needs `uvx` and the network), I did not load `apm-authoring` (it is missing from the skills directory), and the drift script has nothing to parse in a change with no code.
