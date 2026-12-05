## Change 1

Each added or changed sentence below has a class and two different inputs inside the skill's scope. None restates an existing rule or is a third exception.

| Sentence (location) | Class | Two inputs |
| --- | --- | --- |
| Guarantee of a dependency: "…and its source is not a decision record, such as a base image's README, state the guarantee in **Context**…" | A guarantee that a rule depends on, where the source decides whether Context states it. This gives the existing Context rule its boundary. | A base image's README promising trust-store handling; a library's documented thread-safety promise. |
| Same bullet: "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." | The guarantee's source is another record. | A guarantee that comes from another accepted record's retry limit; one that comes from a record in another repository. |
| Template Context: "…and no rule of this record or another is restated (**One home**)." | Context restating rules. This cites One home where the agent reads it. | A Context that copies the record's own timeout rule; a Context that copies another record's rule. |
| Numbers freeze: "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`." | Citing across repositories. | A service record citing a platform-wide record; an infrastructure record citing a service repository. |
| Numbers freeze: "Every record the text cites appears under **Related ADRs**, except a retired number…" | Citation completeness. | A Justification citing `ADR-0091 R7`; a Negative item citing a record from another repository. |
| One home: "stated once, in one rule. Everywhere else, cite it by number…" | Where a requirement lives. | A Confirmation entry; a Justification reason. |
| One home: "Where you cite a rule of another record… name what the rule is about, not what it decides…" | Cross-record citations that drift. | A Consequences line; a Justification line. |
| One home: "In the rule's own record, a section other than **Rules** and Context may say what the rule decides…" | A boundary on One home. | A Negative cost citing R5; an Open point citing the rules it affects. |
| **Cite only what the reader needs** (all sentences) | Citations that add nothing for a checker or approver. | A "see also" in a Justification; a rule that says another rule "still applies". |
| Every requirement is a rule: "…it cites the rule that states it (**One home**), not the record." | Confirmation and Implementation notes referring to a requirement. This is a rewording. | A Confirmation line; an Implementation note. |
| No pointer rules: "…or only repeats a requirement of another rule… give it in the Justification." | A rule that adds a number and no requirement. | A rule duplicating a timeout rule; a rule re-stating a term's extent. |
| Drafting checklist: the added rule names and "Then read every sentence outside **Rules** that cites a rule…" | The pre-publication read. This is a citation in a checklist. | A record whose Context cites a rule; a record whose Consequences cite one. |

Verdict: general change

## Change 2

| Sentence | Class | Two inputs |
| --- | --- | --- |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | Worst-case duration of a retrying wait. | A readiness poll around `kubectl wait`; an HTTP client retry wrapper. |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | A time budget that is checked only between attempts. | A polling loop of the form `while now < deadline`; a retry helper with a total budget. |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | What the finding asks for, by kind of regression. | A replaced build step that now hangs longer; a replaced client that prints less on failure. |

The deleted examples and the loop formula need no class.

Verdict: general change

## Change 3

Sentences that give an existing rule a condition, each with two inputs, are grouped below. All of them pass.

- **Goal** (§3, §11): a how-to question with another route, against a crash that needs no goal sentence.
- **Ownership** (§4, §11): a failure through a stack, against a typo or dead link in the project's own files.
- **Nearest hit** (§4): a search that returns only a different-symptom issue, against one that returns a will-not-fix proposal.
- **Null search** (§4): a form with a "searched for" field, against a plain description box.
- **Dependencies between reports** (§4, §11): several reports from one session, against a single report.
- **Observation as grounding** (§5 Q4): a crash, against a 404 link.
- **Plain-words grounding example** (§5 Q4): behavior the project never documented, against a personal preference.
- **Evidence kinds** (§6): mixed reporter and agent transcripts, against all-own output.
- **Redaction sentence** (§6): a reproducer with substituted names, against one with nothing changed.
- **Version of layers** (§6): a library defect through a framework, against a static-file defect.
- **§8 default order**: a library defect with a reproducer, against a short documentation defect.
- **§11 preamble and items**: a question, against a colleague message.
- **Self-filed issue** (project-conventions): an issue in the author's own repository.
- **Who else is blocked, out of scope, alternatives, proposed before, grounding for a request** (request-genre): a request for a new dependency, against a request for a flag.
- **Case 7**: a misspelled variable in a docs page, against a wrong default in a help text.

The sentences below fail the test. Each restates a rule that is already stated elsewhere.

1. `request-genre.md`, slots intro: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
   - The headings clause repeats the added §8 sentence "one that fits in a few paragraphs carries no headings".
   - "Each fact appears once" repeats the §7 and §9 rule that every section carries a fact absent from earlier ones.
   - The setting clause repeats the negative-result rule of §3, which the Alternatives bullet two items below already cites.
   - Rule: 7, state each rule once.

2. `SKILL.md` §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
   - It restates the slot-condition rule of `request-genre.md` and the headings rule of the sentence just before it.
   - Rule: 7.
   - The question reference is unchanged and its slots carry no conditions, so for questions the sentence restates a rule that does not exist.

3. `request-genre.md`, prior-proposals slot: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
   - It cites §4 and also copies the condition that the same diff adds to §4. The two copies will drift.
   - Rule: 7, which says to cite and not restate the condition.

4. `colleague-message.md`, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."
   - It copies the boundary the diff adds to §3, including the list of cases that need no goal.
   - The row should cite §3. The previous "Holds" did.
   - Rule: 7.

5. `colleague-message.md`, Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."
   - It copies the condition the diff adds to the §6 version rule.
   - Rule: 7.

Verdict: contains patches
