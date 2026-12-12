# Final review: `d79c43d..HEAD` (4f69810, change-description-authoring 1.4.0)

**Task statement:** none was handed over. The claimed cases come from the commit message, the README hunk and the skill's own text, and item 2 is answered from those sources alone.

**Change type:** no code. The drift script was not run, because there are no members or comments to parse. The analogues of §2a were used under every item.

**Skills loaded:** `final-review`, `english-developer-style` (§4 and §4a) and `test-authoring`. `apm-authoring` is not in the skills directory I was given, so I did not load it. Its rules (*One canonical example per concern*, *Fix a bad output where the rule stops*) are therefore not cited.

**Checks run:** `scripts/check-skill-descriptions.py` passes. `make check` (`apm pack --check-versions --check-clean --dry-run`) completes and writes nothing. No file was changed.

## Item 1: Comments consistent with the code and with each other

Analogue: every statement the changed files make about each other. That covers section references, the rows of the slot tables, the examples, the checklist, the README and the version strings.

1. **The new What-slot rule fails the skill's own worked example.**
   - `SKILL.md:254` ("The orphan sync is requeued with backoff on failure instead of being dropped.") is the sentence the diff shows in one hunk.
   - The *Translation* checklist item at `:826` says to delete such a sentence. The rule at `:342-349` says a decision does not exempt it.
   - The *After* example at `:353-356` carries the same shape the rule bans. Its second sentence reads "with the pool open from startup it sends directly", which is the *Before* sentence's lead-in followed by "Y now calls Z".
   - The table row at `:195` still asks for "the behavioral change", which one hunk often shows.
   - Request: rewrite `:254` and the second sentence of `:353-356` to carry only the reason (`QueryExecutor.execute used sendWithRetry only to reopen a closed pool`). Change the row at `:195` to "what the diff does not show: why this behavior, the rejected alternative".

2. **The After example puts an outcome in prose, and the text claims otherwise.**
   - `:353` ("a caller that runs before startup completes fails at once instead of opening the pool on demand") states the outcome.
   - `:358-360` says the same outcome goes on its own `User-visible:` line.
   - `:231` says a fact in slot 3 is not restated in slot 2.
   - The commit message says the example "no longer puts an outcome in prose".
   - Request: drop the outcome from the first sentence and keep the reason. For example, "The pool opens at startup, so `execute` no longer needs to reopen it."

3. **The changelog row cites a rule that does not say what it cites.**
   - `:475` says the changelog entry carries "the condition alone (§2, slot 2)".
   - Slot 2 at `:91-95` says "name what found it". It never says "condition alone".
   - So there are three different instructions for the same defect: the commit body says to name what found it, the changelog says to give the condition alone, and the pull request Why slot (`:193`) still asks for the symptom and the condition.
   - Request: say in slot 2 what the sentence carries for an audited defect, namely what found it and the condition that reaches it. Then make the pull request Why slot and the changelog row point at that sentence.

4. **"Where reading the code or an audit found the defect" can be read two ways.**
   - A defect a user reported, whose cause was then found by reading the code, fits the clause. An agent that follows it writes "Reading the code found this" and drops the observed symptom.
   - Request: add "only where nobody observed the defect failing; a reported defect keeps its observed symptom". This is also row 1 of the table in item 3.

5. **The open-question rule conflicts with the commit-body case.**
   - `:461` and `:836` say a maintainer-only question is kept in the Scope slot.
   - `:823` and `:281` say the Scope slot is absent from a description that §4 rule 5 makes a commit body.
   - An agent that follows both either writes an open question into permanent history or drops it.
   - Request: add the condition "only while the description stays a pull request description; where it becomes the commit body, the question goes in a comment on the pull request". This is also row 3 of the table.

6. **"Translation" is a coinage.**
   - It appears at `:343` ("is translation") and at the checklist label `:826`.
   - The base calls the same thing "paraphrase of the diff", at the §7 bullet, which the change itself extends at `:760-763`.
   - Request: use "paraphrase of the diff" in both places. The change defines no new term.

- **Terms with a source:** "audit", "by construction" and "derived" (all of them ordinary words, not terms).
- **Over-compressed shapes:** none found. `:92-95` ("name what found it and end the sentence there") is clear.

## Item 2: Claimed cases covered

Analogue: each claimed case against the section that handles it. The commit claims:

| Claimed case | Section | Covered |
| --- | --- | --- |
| Slot 2: audited defect, no predicted failure, no "none seen"; derived consequence traced | `:91-101`, the checklist Symptom item `:802-806` | Yes. The detection is the checklist. Finding 3 is the exception. |
| Changelog names the condition alone | `:475` | The citation is wrong. See finding 3. |
| What slot: hunk translation; public identifier named once | `:342-363`, the §7 bullet, checklist Translation | The rule is stated. The skill's own example fails it (finding 1). The §5 exception exists at `:684-686`. |
| Rejected alternative stated as a fact about merged code | `:368-372`, checklist Alternatives | Yes |
| Open questions: answered, kept in Scope, or dropped | `:458-466`, `:836-839`, the Scope row | Yes. Conflicts with rule 5 (finding 5). |
| README summary | `README.md:23-32` | Matches. |

**Commands the change tells someone to run:** none.

**Version bump 1.3.0 to 1.4.0:** the commit message does not claim it.
- It sits in four places: `marketplace.json`, the package `apm.yml`, the root `apm.yml` and the pinned lists. `make check` is green.
- The bump belongs to the claimed change, since a `feat` raises the minor version.
- Request: one sentence in the message that claims it.
- Label: taste.

**Unclaimed behavior hunks:** none.

## Item 3: Boundaries, partitions and the negative control

Analogue: the genres and situations the change claims, plus the table of added instructions.

**Partitions without evidence.** The commit states that the open-question rule (maintainer branch) and the What-slot example were not re-run. It also says no trial covered the "fixed by an audit" case on an input where the symptom was observed.

**Added instructions:** 7. The instructions are: the audit-found rule; the derived-consequence trace; the hunk-paraphrase rule; naming a public identifier once; rejected alternatives stated as a fact about the merged code; the open-question rule; and the new checklist lines. Each checklist line restates a rule, so none gets its own row.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:91-93` "Where reading the code or an audit found the defect … end the sentence there" | a user-reported crash whose cause was found by reading code | "Reading the code found this", with the observed exception dropped | "only where nobody observed the defect failing" |
| `:368-372` "stated as a fact about the merged code" | a tried approach with a measurement, as in the `<details>` example at `:375-379` | a mechanism restated about code that was never merged, or the measurement dropped | "for the one-sentence What-slot alternative only; a tried approach keeps its measurement" |
| `:461-464` "keep it in the Scope slot as a question" | a description that §4 rule 5 makes the commit body | an open question written into permanent history | "only while the description stays a pull request description" |

Not findings: `:98-101` (the trace ends where a caller sees the effect, a condition the rule states itself), `:342-349` (a one-hunk change still has its reason, which the rule keeps), `:353` (a public identifier is exempt, `:346-349`).

## Item 3a: Level, placement and the environment

Analogue: which file holds each rule and whether the registration is what the gate checks.
- The rules sit in the sections the change's own cross-references name.
- The registration entries match the gate: `make check` and the description-length script pass.
- Finding: none.

## Item 4: Names by content, not by position

Analogue: the change's own headings, cross-references and case names.
- `:826` "Translation:" is the coinage in finding 6. It is a name, not an ordinal.
- Ordinals in the new text: none.
- Finding: none beyond finding 6.

## Item 5: The failure report

Analogue: whether each new rule has a detection that detects that rule.
- Slot 2 audit rule: the checklist Symptom item detects it.
- Derived consequence: the Symptom item detects it ("traced in the code and marked as derived").
- Translation: the checklist item detects it. Its test, "where the diff still says it", is weaker than the rule's "even under a lead-in that states a reason", so a sentence with a stated reason passes the check while failing the rule. See finding 1.
- Open question: the Discussion item detects it.
- Finding: none beyond finding 1.

## Item 6: What the writer says it verified

Analogue: an exemplar that passes, a bad case that fails, and a noise control.
- The commit gives counts. Without a symptom rule both drafts predicted a failure. Under a word ban 5 of 10 stated none seen. With the final wording 0 of 2 did.
- Retold obstacle: from 2 of 4 drafts to 0 of 4. Open question: from 3 of 3 to 0 of 4. Hunk translation persists in about one draft in two.
- It states that the current open-question rule and the What-slot example were not re-run.
- No run is reported on an input where the added item is noise. Examples are a change with no audit and no open question, or a one-hunk change whose What slot would be emptied by the Translation item. Nothing shows that those outputs did not grow or shrink.
- The claim "This skill has no cases under research/" fits. `research/change-description-authoring/` holds only phase files.
- Request: run a draft on a one-line change and on a change with no audit, and report that the outputs did not grow.
- Label: substantive, because it is the negative control the skill asks for.

## Item 7: Siblings of the change

Analogue: places that enumerate or route to the skill.
- **The version:** `1.3.0` and `1.4.0` are consistent across the package `apm.yml`, `marketplace.json`, the root `apm.yml` and `apm.lock.yaml`. No other mention of `1.3.0` exists.
- **The description string:** unchanged and identical across the package, `marketplace.json` and the root `apm.yml`.
- **The README's list of skill content:** updated.
- **Sibling surfaces of the audit rule:** the pull request Why slot (`:193`) and the changelog row (`:475`). See finding 3.
- **Old counts:** the sentences "Five slots" and "Six slots" still hold. Nothing in the change adds a slot.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The What-slot rule fails the skill's own examples (`:254`, `:353-356`) and the row at `:195` | Substantive | `SKILL.md:254`, `:353`, `:195` | 1 |
| The After example states an outcome in prose, against `:231`, `:358` and the commit message | Substantive | `SKILL.md:353` | 1 |
| The changelog row cites slot 2 for "condition alone", which slot 2 does not say; three surfaces disagree | Substantive | `SKILL.md:475`, `:91`, `:193` | 1 |
| The audit-found condition also fits a reported defect whose cause was read from code | Substantive | `SKILL.md:91-93` | 1 (table row 1) |
| The open-question rule conflicts with the commit-body case (rule 5) | Substantive | `SKILL.md:461`, `:823` | 1 (table row 3) |
| "Translation" is a coinage; the base word is "paraphrase of the diff" | Substantive | `SKILL.md:343`, `:826` | 1 |
| The "merged code" rule has no clause for a tried approach with a measurement | Substantive | `SKILL.md:368-372` | 3 (table row 2) |
| No noise control reported for the new instructions | Substantive | commit message | 6 |
| The 1.4.0 bump is not claimed in the commit message | Taste | `apm.yml`, `marketplace.json` | 2 |

**Limits of this review:** `apm-authoring` was not available, so the rules it names are not cited. The drift script was not run, because the change has no code.
