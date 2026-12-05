## Change 1

**Sentences:**

1. "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
   - **Class:** a record that relies on a dependency's promise documented outside any decision record. This gives the existing Context instruction its missing boundary (rule 4).
   - **Inputs:** a record on request timeouts that relies on an HTTP library's documented connection reuse; a record on log shipping that relies on a cloud provider's documented retention.
2. "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
   - **Class:** a record that relies on a guarantee another team's record decided.
   - **Inputs:** a service record that relies on the platform repository's record on token lifetime; a record on schema migrations that relies on an org-wide record on backup frequency.
   - **Patch:** "by what it is about" restates the condition of **One home**.
3. Context template: "No requirement belongs here, and no rule of this record or another is restated (**One home**)."
   - **Class:** Context prose that drifts into restating rules.
   - **Inputs:** a Context that summarizes the record's own retry rule; a Context that paraphrases a neighboring record's encryption rule.
   - **Patch:** it restates the condition of **One home**.
4. **Numbers freeze**: "and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
   - **Class:** citations across repositories.
   - **Inputs:** a service record citing a platform repository's rule; a library record citing an org-wide security record.
5. "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
   - **Class:** cited records missing from Related ADRs. This is one exception.
   - **Inputs:** a Justification citing a record on caching; Consequences citing a record on deployment regions.
6. **One home**: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
   - **Class:** citing requirements, including in older records without numbers.
   - **Inputs:** an Open point citing a rule of its own record; a Justification citing a pre-numbering record.
7. "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides …"
   - **Class:** citations across records that paraphrase the cited decision.
   - **Inputs:** Negative citing another record's retry limit; Context citing a platform record's allowed regions.
8. "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number, as **Negative**, **Open points**, and **Confirmation** do."
   - **Class:** where a record may summarize its own rules. This is a boundary.
   - **Inputs:** Negative naming a changed default by rule number; an Open point naming the rule whose value it asks for.
9. "A restatement drifts." and "A table that summarizes rules holds rule numbers."
   - These reword existing text.
10. **Cite only what the reader needs**, its first sentence: "a citation earns its place where removing it would change what a checker tests, or would leave an approver without the reason for a rule or the cost of a consequence."
    - **Class:** citations that change nothing for any reader.
    - **Inputs:** a record on logging formats with a "see also" to an authentication record; a record on a new cache listing the rules it must not break.
11. The rest of **Cite only what the reader needs**: the list of citations to leave out, "A rule in force applies to every change …", and "rewrite the citing rule rather than adding a citation."
    - **Class:** same as sentence 10.
    - **Inputs:** a record on queue retries citing an unrelated rule on queue naming; a record on database migrations reminding readers that the backup rule still applies.
12. **Every requirement is a rule**: "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
    - **Class:** Confirmation or Implementation notes that point at a record instead of a rule.
    - **Inputs:** Implementation notes saying "as ADR-0091 states"; Confirmation naming a record instead of a rule.
    - **Patch:** it restates the condition of **One home** ("Everywhere else, cite it by number").
13. **No pointer rules**: "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement."
    - **Class:** rules that add no requirement.
    - **Inputs:** a rule that says "R3 also applies to batch jobs" with nothing else; a rule that repeats another record's token-expiry requirement.
    - **Patch:** the clause "only repeats a requirement of another rule" restates **One home** ("a requirement is stated once, in one rule").
14. "Leave it out; where an approver needs the link, give it in the Justification."
    - **Class:** what to do with a pointer rule.
    - **Inputs:** same as sentence 13.
15. Drafting check: the extended list of rules and "Then read every sentence outside **Rules** that cites a rule … against **One home** and **Cite only what the reader needs**."
    - **Class:** checking citations before publishing.
    - **Inputs:** a Context citing a neighboring record; Consequences citing a rule of the record itself.
    - The list names rules, and under rule 7 that naming is a citation.

Verdict: contains patches

**Patch sentences:**

- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
  - **Rule 7:** "by what it is about" restates the condition of **One home**. The boundary itself is a fix and could stay as "cite its rule as **One home** says".
- "No requirement belongs here, and no rule of this record or another is restated (**One home**)."
  - **Rule 7:** it restates the condition of **One home**, which now names Context itself.
- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
  - **Rule 7:** it restates "Everywhere else, cite it by number" from **One home**.
- "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement."
  - **Rule 7:** the added clause about repeating a requirement restates **One home**.

## Change 2

**Sentences:**

1. "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
   - **Class:** estimating how long a waiting loop takes to fail in the worst case.
   - **Inputs:** a deploy script that polls a cluster API with no request timeout set; a startup wait that retries a database connection through a driver with a default connect timeout.
2. "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
   - **Class:** loops whose deadline is checked only between attempts.
   - **Inputs:** a shell `until` loop that tests elapsed seconds before each `curl`; a Go retry loop that checks the context deadline before each dial.
3. "The request is a run of that fault on the new mechanism, with its duration and its output."
   - This rewords the existing request.
4. "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
   - **Class:** what a replacement owes when it fails later or prints less.
   - **Inputs:** a polling loop that replaces a build tool's built-in health wait; a raw HTTP client that replaces an SDK client and drops the error body.
   - **Where it stays quiet:** a replacement that fails sooner and prints the same.
5. The examples removed from the parenthesis are deletions and need no class.

Verdict: general change

## Change 3

**Sentences:**

1. §3, the Goal rule's heading, "A maintainer who knows another way …", and "A crash, a red build, a typo, or a broken page is its own goal …"
   - **Class:** reports where the step may not be the only way to the task. This gives the rule its boundary (rule 4).
   - **Inputs:** a question on how to make a parser skip comments; a request for a CSV export flag.
   - The changed Test follows the same boundary.
2. §4, Ownership: "where more than one could" and "Where the symptom sits in the project's own files … no isolation is owed."
   - **Class:** defects with only one possible owner. This is a boundary plus the test that tells.
   - **Inputs:** a dead link on a docs site; a crash whose stack trace stops in the library's own code.
3. §4: "The nearest hit is the closest item the search returned, one with another symptom included …"
   - **Class:** searches that return related but different reports.
   - **Inputs:** a timeout search that finds a closed issue about another error in the same client; a search that finds a discussion about a neighboring flag.
4. §4: "Where the search found nothing, the report says so only in a slot the form or the genre has for what you searched … with no such slot, the query goes to the hand-over note."
   - **Class:** null search results.
   - **Inputs:** a GitHub form with an "I searched existing issues" field; a mailing-list report.
5. §4, Count: "Where the count produced several reports, or a related report is known …" and "A single report with no known relative says nothing about dependencies."
   - **Class:** when to state dependencies between reports.
   - **Inputs:** a protocol bug split between a client and a server; a single crash report.
   - The second sentence only repeats the boundary in negative form. It is noise under rule 1, but not a patch.
6. §5, question 4: "Where the observation shows the expectation by itself … the observation is the grounding and needs no sentence of its own."
   - **Class:** expectations that need no stated grounding.
   - **Inputs:** a segfault in a CLI tool; a docs link that returns 404.
   - The new example ("nothing in the documentation promises this …") is an example change with the same class.
7. §6: "the report says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
   - **Class:** when to label the kind of evidence.
   - **Inputs:** a report mixing a user's log with your own reproduction; a vendor ticket quoting support's observation next to yours.
8. §6, Redaction: "Where you changed or removed anything … and where nothing changed, say nothing."
   - **Class:** the redaction notice.
   - **Inputs:** a public report with a substituted hostname; a report on a public library with no private data.
9. §6, Versions: the heading and the test now carry "whose behavior the symptom could depend on" and "whose version could change the outcome", and an example follows ("A misspelled name in a README …").
   - **Class:** which layers need a version.
   - **Inputs:** a TLS failure through a proxy and a JDK; a wrong default printed in a CLI's help text.
10. §8, first part: "Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected."
    - **Class:** reports with no form.
    - **Inputs:** a mailing-list report; an email to a small project with no tracker.
    - **Patch:** see the list below.
11. §8: "The parts below follow it in this order, each only where its condition holds: …"
    - **Class:** same as sentence 10.
    - **Inputs:** same as sentence 10.
    - **Patch:** see the list below.
12. §8: "A report whose parts fit in a few sentences carries no headings …"
    - **Class:** short reports.
    - **Inputs:** a dead-link report; a one-command crash report.
13. §8: "A request and a question take the slots their references name, in that order, under the same rule: …"
    - **Class:** short requests and questions.
    - **Inputs:** a two-paragraph feature request; a question about an option's documented default.
    - **Patch:** see the list below.
14. §11, intro: "An item applies only where the rule it asks about applies …", "An item that applies is answered by pointing at a sentence …", "they go in the review or the hand-over note", and the sentence on issues you fix yourself.
    - **Class:** conditional checklist items, and where the reviewer's answers go.
    - **Inputs:** reviewing a typo report; reviewing an issue a developer files in their own repository before fixing it.
15. §11, the items Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, and Redaction gain conditions.
    - **Class:** same as the rules they cite.
    - **Inputs:** same as the rules they cite.
    - **Patch:** see the list below.
16. §11, the Form and Request items cite §8 and `request-genre.md` without restating conditions.
    - These are fine.
17. `colleague-message.md`, Goal row.
    - **Class:** colleague messages that ask how to do something.
    - **Inputs:** asking how to seed a test database; asking how to rotate a staging key.
18. `colleague-message.md`, Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
    - **Class:** colleague messages with a CI or deploy link.
    - **Inputs:** a red CI job link with the failing assertion; a deploy log link with the error line.
19. `colleague-message.md`, Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."
    - **Class:** tool versions in colleague messages.
    - **Inputs:** a build failing only on a local JDK; a test failing on CI as well.
20. `project-conventions.md`: the acceptance criterion as the one slot a backlog item lacks, and "need no line in it."
    - **Class:** backlog items and issues you fix yourself.
    - **Inputs:** a backlog feature item; an issue filed before a self-fix.
21. `request-genre.md`, the duplicate-search wording.
    - This is a reword.
22. `request-genre.md`, slots intro: "Every request carries the first two." and "Each other slot appears only where its condition holds …"
    - **Class:** request slots that are owed only under a condition.
    - **Inputs:** a request for a new config option; a request to change a default.
23. `request-genre.md`, slots intro: "and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
    - **Class:** same as sentence 22.
    - **Inputs:** same as sentence 22.
    - **Patch:** see the list below.
24. `request-genre.md`, the slots Who else is blocked, Out of scope, Prior proposals, and Alternatives gain conditions.
    - **Class:** request slots that are owed only under a condition.
    - **Inputs:** a request that adds a dependency; a request for a docs anchor.
    - Two of these sentences are patches; see the list below.
25. `request-genre.md`, Grounding: "the grounding is then the task and what it costs today, stated as such, with who else has it where you know."
    - **Class:** grounding for a genuinely new need.
    - **Inputs:** a request for a new export format; a request for a new hook point.
26. `worked-cases.md`, the intro and case 7.
    - **Class:** a report that is only its core.
    - **Inputs:** a wrong default value in a help text; a dead link in a README.

Two concerns are not patches under rule 9, but the author should check them:

- **Rule 2:** the misspelled-name example now appears in §5 question 4, the §6 version rule, §8, and case 7. Examples drawn from one place teach the agent that the rules are about that place.
- **Rule 6:** case 7 is "constructed". Only the author can tell whether it quotes the input of the case behind this change.

Verdict: contains patches

**Patch sentences:**

- "Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected."
  - **Rule 7:** it cites the core and also restates it. The two copies already differ: §7 says "did or observed" and "the one piece of evidence".
- "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …"
  - **Rule 7:** it restates, in new words, the boundaries of question 4 and of the §6 version rule.
- "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
  - **Rule 7:** it restates the new slots intro of `request-genre.md`. It also gives the question's slots conditions that `question-and-support-ticket.md` never states.
- "… and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." (`request-genre.md`)
  - **Rule 7:** it restates the "One kind moves" sentence of the Alternatives slot, the §3 negative-result rule, and the no-repetition rule of §7 and §9.
- "… otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." (`request-genre.md`)
  - **Rule 7:** it cites §4 and restates its condition.
- "… it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." (`request-genre.md`)
  - **Rule 7:** this copy of the §3 rule was edited alone, and it now drops the "under a heading" that §3 still allows.
- The conditions added to the §11 items:
  - Goal: "where a reader could know another way to what you were doing"
  - Ownership: "where more than one project could own the defect"
  - Duplicates: "where the search found something"
  - Count: "where there are several reports or a related one is known"
  - Grounding: "where the core does not show the expectation"
  - Attribution: "where a reader could take one kind of evidence for another"
  - Reproducer: "whose version could change the outcome"
  - Redaction: "where anything was changed"
  - **Rule 7:** the new intro already says each item applies only where its rule applies, so these clauses restate the rules' conditions. The Grounding clause already drifts from question 4's wording. The Form and Request items show the form that only cites.
