# Final review: `d79c43d..HEAD` (4f69810)

**Task statement:** none was given, so the claimed cases come from the commit message, the package README hunk and the skill's own sections. This is a change with no code (a skill package), so §2a analogues apply under every item. I ran the drift script and it printed nothing, because there are no members to parse.

**Limits of this review:**
- `apm-authoring` is not in the skills directory, although the task names it. I did not load it.
- I did not read `english-developer-style` §4 in full, so the dense-sentence check is by eye only.
- `make check` needs `uvx` and the network, so I checked version alignment by hand. All four places say 1.4.0: `apm.yml`, the package `apm.yml`, `marketplace.json`, and the README (which carries no version).

## Item 1: comments consistent with each other (analogue: cross-statements)

Checked: section references, the "measured" counts, the README against the SKILL, and the checklist against the rules.
- The counts match the commit message: "two of two" for derived symptoms, and "three of three" for open questions.
- The §7 pointer and the "§2 asks for what changed that the diff does not show" claim are true.

**Finding 1 (substantive):** `SKILL.md` (What-slot worked example, ~lines 351–360) contradicts its own rules in three ways.
- The *After* text puts an outcome in prose: "a caller that runs before startup completes fails at once". The next paragraph then says that outcome "goes on its own line under User-visible changes". The skill also says a fact stated in slot 3 is not restated in slot 2. The commit message claims the example "no longer puts an outcome in prose", which is false.
- Its second sentence ends "it sends directly". That is `sendWithRetry` to `sendDirect`, which the diff shows and which the new rule calls translation.
- The request: drop the outcome clause from *After*. Keep the reason ("used `sendWithRetry` only to reopen a closed pool") and cut "it sends directly".

**Finding 2 (substantive):** the §8 *Translation* checklist item says "delete each sentence of the What slot in turn; where the diff still says it, leave it deleted".
- This has no exception for a public identifier, though §2 makes one (name it once). It also has no exception for the reason, though §2 says to keep the reason.
- On a one-hunk fix it empties the What slot, whose rule says to name the behavioral change.
- The commit message says drafts check against §8, not §2. The request is to carry both exceptions into the checklist item.

**Finding 3 (taste):** the new term "translation" and the old "paraphrase of the diff" (§7, line 760) name one concept, and "derived" and "predicted" are used loosely. I prefer one word each, but both readings are right.

**Churn, not filed:** the line wrap at "wanted. Leave" (~line 463).

Coined terms: none that need a definition.

## Item 2: claimed cases covered

| Claim | Where it is handled |
| --- | --- |
| Audit-found defect is named by what found it, with a before/after example | §2 slot 2 table (line 81) and lines 90–95; checklist *Symptom* |
| Derived consequences are traced to the caller and marked as derived | Lines 96–100; checklist *Symptom* |
| "Say so" kept only for a defect with no symptom by construction | Lines 94–95 |
| Hunk translation is cut, a public identifier is named once, with an example; §7 points to the rule | Lines 342–360 and 760; checklist *Translation* |
| Rejected-alternative mechanism is a fact about the merged code | Lines 368–372; checklist *Alternatives* |
| Open questions are answered, kept in Scope, or dropped | Scope row, lines 458–464; checklist *Discussion* |
| Changelog row 3 gives the condition alone for an audit-found defect | Row 3 |
| Version bump to 1.4.0 | Aligned in the three files above |

- **Commands to run:** none.
- **Hunks beyond the claim:** none found.
- **Not covered:** the example claim in Finding 1 is false, so that case is covered wrongly rather than missing.

## Item 3: boundaries, partitions, negative control (analogue: added instructions)

Added instructions: 6, with one row. The six are the audit rule, the derived-consequence rule, the translation rule, the rejected-alternative rule, the open-question rule and the changelog row.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:81`, `:90` "name what found it and end the sentence there" (also changelog row 3, "the condition alone") | an audit-found defect that a user has since hit, with a log line | "An audit found this", or the condition alone, and the log line the on-call reader greps is dropped | "only where no one has observed the symptom" |

Not findings: `:96` (a derived consequence has to be traced, so it does not fire on noise), `:368` (the obstacle rule fires only on an obstacle the change removes), `:458` (the open-question rule has its own drop condition).

**Finding 4 (substantive):** the row above. The wording is "end the sentence", but the table cell and changelog row 3 read as ending the slot. The request is to add "only where no symptom has been observed; an observed symptom is still quoted".

**Partitions:** the audit and the code-reading cases share one rule. The commit message admits the current open-question rule and the What example were not re-run.

## Item 3a: level and placement

- The rules sit in the sections of their artifacts: commit-body slot 2, the PR What and Scope sections, and the changelog row.
- The README summary is the only other surface that lists them, and it was updated.
- The skill's `description` frontmatter was not widened, so nothing is needed there.
- None.

## Item 4: names by content

None. Headings and cross-references use content ("the What slot", "slot 2").

## Item 5: failure report (detections)

The new checklist items detect the rules they are attached to, with one gap: *Translation* does not reach the identifier or reason exceptions (Finding 2).

## Item 6: what the writer says it verified

- The commit message gives blind-draft counts per rule, but no draft output is stored. There is no `research/` case for this skill, and the message says so.
- The message admits that the current open-question rule and the What-slot example were not re-run.
- The What example fails the rule it illustrates (Finding 1), which a rerun would likely have shown.
- The counts, such as "none of two", are very small samples.

## Item 7: siblings

- **Places that list members:** none were added, and the version is aligned in the manifest, the marketplace file and the package `apm.yml`. `apm.lock.yaml` has no entry for this package.
- **Other text on the same facts:** `merge-model.md` and the `.apm/instructions` file have no statement about absent symptoms or open questions that conflicts.
- **PR-description Why slot (line 83):** it still reads "the problem, the symptom, the condition" and does not carry the audit rule. A PR draft reads it first. The row for the commit-body slot 2 does, and the "slots 1 and 2 are the body's slots" sentence covers it. Taste.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| What-slot example puts an outcome in prose and keeps "it sends directly", against its own rules and the commit message | Substantive | `SKILL.md` ~351–360 | 1 |
| *Translation* checklist item lacks the identifier and reason exceptions and would empty the What slot | Substantive | `SKILL.md` ~826 | 1 |
| "Translation" and "paraphrase", "derived" and "predicted" used loosely | Taste | `SKILL.md` ~342, 760 | 1 |
| "Name what found it" can drop an observed symptom's literal | Substantive | `SKILL.md:81`, changelog row 3 | 3 |
