## Change 1

**Changed and added sentences**

- **Guarantee of a dependency**: "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
  - Class: a record that depends on a promise made somewhere other than a decision record.
  - Inputs: a record on service-to-service TLS that depends on a base image's entrypoint trusting the certificates in a directory; a record on retries that depends on an HTTP client library's documented retry behavior.
  - This gives the old sentence its missing boundary (rule 4), so it is a fix.
- **Guarantee of a dependency**: "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
  - Class: a guarantee that another record already states as a rule.
  - Inputs: a service record that depends on the token lifetime set by a platform team's record in another repository; a caching record that depends on the eviction rule of a sibling record.
  - It sends the writer to **One home** by name and doesn't restate that rule's condition.
- **Template, Context placeholder**: "and no rule of this record or another is restated (**One home**)."
  - Class: a Context section that drifts into the text of rules.
  - Inputs: the Context of a superseding record that summarizes what the old record decided; the Context of a record that describes a neighboring record's rate limit.
  - It is a citation, placed where the writer fills the section.
- **Numbers freeze**: "and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
  - Class: citing a rule across repositories.
  - Inputs: a service repository citing an organization-wide platform record; a library citing a record in the application that uses it.
- **Numbers freeze**: "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
  - Class: a citation whose target the reader has to find.
  - Inputs: a Justification that cites another record's retry limit; a record that supersedes one rule of an older record.
  - The rule has one exception, and **Record numbers** explains why it exists.
- **One home**: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
  - Class: a requirement mentioned in more than one place.
  - Inputs: a Negative item that refers to an upgrade rule; a citation of an old record that has no rule numbers.
- **One home**: "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides …"
  - Class: a citation of another record that would drift once that record is superseded.
  - Inputs: a Justification citing another record's retry limit; a Context section citing a platform record's key-rotation rule.
- **One home**: "A restatement drifts." This is a reason and changes no behavior on its own.
- **One home**: "In the rule's own record, a section other than **Rules** and Context may say what the rule decides …"
  - Class: a rule's own record discussing that rule.
  - Inputs: a Negative item that names the default changed by R4; an open point that names the value R2 is waiting for.
  - This is the rule's boundary, not a third exception.
- **One home**: "A table that summarizes rules holds rule numbers." This is reworded and asks for nothing new.
- **Cite only what the reader needs** (the whole new bullet)
  - Class: citations that add nothing a checker or an approver uses.
  - Inputs: a "see also ADR-0012" in a record about logging; a rule that ends "R5 of ADR-0040 still applies".
  - Quiet input: a citation of the rule that sets the value a new rule depends on.
  - No existing rule covers citations in prose: **No pointer rules** covers only rules.
- **Every requirement is a rule**: "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
  - Class: Confirmation or Implementation notes that point at a requirement.
  - Inputs: a Confirmation entry that names the test for another record's rule; an Implementation note that refers to a migration requirement.
  - It tightens the old sentence and cites **One home**.
- **No pointer rules**: "only repeats a requirement of another rule … Leave it out; where an approver needs the link, give it in the Justification."
  - Class: rules that add a number and no requirement.
  - Inputs: a rule that copies another record's timeout; a rule that says "ADR-0091 R7 applies to this service".
  - It widens the existing rule and says where the link goes instead.
- **Drafting from the user's input**: the added names in the list of rules to read against, and "Then read every sentence outside **Rules** that cites a rule …"
  - Class: the check before publishing, applied to citations outside Rules.
  - Inputs: a Justification that cites three neighboring records; a Context section that quotes another record's limit.
  - These are citations of rules by name.

Verdict: general change

## Change 2

**Changed and added sentences**

- The deleted examples "(a missing image, a peer that does not answer, a wrong credential)" and the deleted loop formula are deletions, so they need no class.
- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
  - Class: estimating how long a replaced waiting mechanism takes to fail.
  - Inputs: a shell loop around `curl` with no `--max-time` that waits for a service to come up; a Java client whose retry wrapper calls a socket with its default connect timeout.
  - Quiet input: a change that replaces no mechanism, where the paragraph doesn't fire.
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
  - Class: loops whose deadline is checked only at the top.
  - Inputs: `while [ $SECONDS -lt 60 ]; do kubectl wait …; sleep 5; done`; a Go retry loop that checks `time.Now().Before(deadline)` before each call.
- "The request is a run of that fault on the new mechanism, with its duration and its output." This is the old sentence without its alternative, so it needs no new class.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
  - Class: a replacement that fails later or prints less than the mechanism it replaces.
  - Inputs: a build target replaced by a polling script; a database client replaced by one that retries quietly.
  - Each clause carries its own condition.

Verdict: general change

## Change 3

**Changed and added sentences in `SKILL.md`**

- **§3, Goal**: the new heading condition, "A maintainer who knows another way to the task answers the goal, not the step", "A crash, a red build, a typo, or a broken page is its own goal …", and the conditional test.
  - Class: reports where the step may not be the only way to the task.
  - Inputs: a question about forcing a library to flush a buffer, where the real goal is a durable write; a CLI flag that doesn't combine with another.
  - Quiet input: a segfault.
  - This gives the rule its missing boundary (rule 4), so it is a fix.
- **§4, Ownership**: "where more than one could" and "Where the symptom sits in the project's own files … no isolation is owed."
  - Class: defects with only one possible owner.
  - Inputs: a dead link in a project's docs; an exception whose stack trace stops in the library's own code.
  - This is a boundary (rule 4).
- **§4, Duplicates**: "The nearest hit is the closest item the search returned, one with another symptom included …"
  - Class: searches that return only related items.
  - Inputs: a tracker search that finds an issue with the same error but a different trigger; a list-archive thread about a sibling option.
- **§4, Duplicates**: "Where the search found nothing, the report says so only in a slot … with no such slot, the query goes to the hand-over note."
  - Class: a search with no results.
  - Inputs: a GitHub form with a "searched existing issues" field; a mailing-list report with no such slot.
  - This is a boundary.
- **§4, Count**: "Where the count produced several reports, or a related report is known, … A single report with no known relative says nothing about dependencies."
  - Class: the dependency statement.
  - Inputs: a protocol change that needs a client report and a server report; one report that is linked to an older one.
  - Quiet input: a single report.
  - This is a boundary.
- **§5, question 4**: "Where the observation shows the expectation by itself, as a crash, a misspelled name beside the right one, or a link that returns 404 does, the observation is the grounding …"
  - Class: expectations that the observation shows by itself.
  - Inputs: a crash; a 404 link.
  - This is a boundary.
  - The changed example of plain wording for a weak grounding is a rewording.
- **§6, Every claim carries its source**: "wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
  - Class: when to label the kind of evidence.
  - Inputs: a report mixing your transcript with a user's log; a report holding only your own run.
  - This is a boundary.
- **§6, Redaction**: "Where you changed or removed anything … and where nothing changed, say nothing."
  - Class: reports with nothing redacted.
  - Inputs: a log with a token replaced by a placeholder; a public reproducer with nothing private in it.
  - This is a boundary.
- **§6, Versions**: the heading condition, the new test, and "A misspelled name in a README fails under any version of the tool that reads it …"
  - Class: symptoms that no version of any layer changes.
  - Inputs: a typo in a README; a wrong constant in source that fails under any compiler.
  - This is a boundary.
- **§8, No form**: "a defect report opens with the core (§7) …" and "the reproducer, where reproducing takes more than opening the place the report names or running the command it pastes."
  - Class: reports filed with no form.
  - Inputs: a mailing-list bug report; an issue in a repository with no templates.
- **§8, No form**: "A report whose parts fit in a few sentences carries no headings: a misspelled name in a document is a title and two sentences (case 7)."
  - Class: short reports.
  - Inputs: a dead link; a typo in an error message.
- **§11, intro**: "An item applies only where the rule it asks about applies … skipped, not answered with 'none'", "An item that applies is answered by pointing at a sentence … or by naming the finding", and "they go in the review or the hand-over note".
  - Class: checklist items whose rule doesn't apply to the draft.
  - Inputs: the Observation set item on a report that has a reproducer; the Extract item on a report with a short log.
- **§11, intro**: the sentence on an issue you file to fix yourself.
  - Class: self-filed issues.
  - Inputs: a TODO you turn into an issue for yourself; a bug you file before you fix it.

**Changed and added sentences in the references**

- **colleague-message**, Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
  - Class: a chat message that carries a run link.
  - Inputs: a red CI job posted in a team channel; a failed deploy that links its log.
- **request-genre**: the slot conditions on "Who else is blocked", "What is out of scope", and "Alternatives", plus "Every request carries the first two. Each other slot appears only where its condition holds …"
  - Class: optional slots of a request.
  - Inputs: a two-paragraph request for a new CLI flag; a request that changes a default and adds a dependency.
  - These are boundaries.
- **request-genre**, Grounding: "the grounding is then the task and what it costs today, stated as such, with who else has it where you know."
  - Class: a new need with no documented promise behind it.
  - Inputs: a request for an export format nobody else has asked for; a request backed by a known user group.
- **worked-cases**: the intro change and case 7.
  - Class: a draft whose parts past the core fail their conditions.
  - Inputs: a misspelled variable on a configuration page; a dead link report padded with OS and version sections.
  - Each sentence has its class. However, the misspelled-name example now appears four times (§5 question 4, §6, §8, and case 7). Rule 2 asks for examples from unrelated inputs. The author, who knows the case, should check case 7 against rule 6: it must not reproduce the input of the case that prompted the change.

Verdict: contains patches

**Patches**

1. **`references/colleague-message.md`, Goal row**: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none".
   - Rule 9 via rule 7: it restates the boundary that §3 now states, and the wording has already drifted from §3 ("where you ask how to do something" against "where a reader could know another way").
   - Before the change, the row said only "Holds", which was a citation.
2. **`references/colleague-message.md`, Reproducer row**: "The versions of your tools only where the failure could depend on them".
   - Rule 9 via rule 7: it restates the condition of the version rule in §6 instead of citing it.
3. **`references/request-genre.md`, prior-proposals slot**: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
   - Rule 9 via rule 7: it restates §4's rule for where the query goes and already disagrees with it.
   - §4 also accepts "a slot the form or the genre has for what you searched", and this slot is the genre's.
4. **`references/request-genre.md`, Alternatives slot**: "it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says."
   - Rule 9 via rule 7: it is an edited copy of §3's negative-result rule, and it now drifts from §3, which still allows "under a heading or in a sentence".
5. **`SKILL.md` §8**: "what the expectation rests on, where the core does not show it (§5, question 4)" and "the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)".
   - Rule 9 via rule 7: each restates the condition of the rule it cites. The version condition already reads differently from §6's "whose behavior the symptom could depend on".
6. **`SKILL.md` §8**: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
   - Rule 9 via rule 7: it states the same rule as the new intro to "The slots" in `references/request-genre.md`: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings". The rule now lives in two places.
7. **`references/project-conventions.md`**: "ownership, duplicates, and disclosure need no line in it."
   - Rule 9 via rule 7: it is a second copy of the §11 sentence on issues you file to fix yourself. The change edited both copies, which is the drift rule 7 warns about.
8. **`SKILL.md` §11, the conditions added to the checklist items**:
   - Goal: "where a reader could know another way to what you were doing"
   - Ownership: "where more than one project could own the defect"
   - Duplicates: "where the search found something"
   - Count: "where there are several reports or a related one is known"
   - Grounding: "where the core does not show the expectation"
   - Attribution: "where a reader could take one kind of evidence for another"
   - Reproducer: "whose version could change the outcome"
   - Redaction: "where anything was changed"
   - Form: "carry only the parts of §8 whose condition holds"
   - Request: "where that slot's condition holds"

   These are rule 9 via rule 7. The new intro to §11 already says that "an item applies only where the rule it asks about applies, and each rule above says when that is". So each clause above restates its rule's condition, which rule 7 doesn't allow even in a final checklist, where only naming the rule counts as a citation. The Grounding clause has already drifted: it says "core" where §5 question 4 says "observation".
