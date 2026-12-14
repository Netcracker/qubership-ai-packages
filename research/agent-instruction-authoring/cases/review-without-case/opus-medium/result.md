## Change 1

- **"Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."**
  - Class: a rule that relies on a dependency's promise documented outside any record.
  - Inputs: a TLS record that relies on a base image's entrypoint loading certificates from a directory; a retry record that relies on an HTTP client's documented connection reuse.
  - This sentence gives the old sentence its boundary.
- **"Where its source is a decision record, cite its rule by what it is about instead (**One home**)."**
  - Class: a guarantee that another accepted record states.
  - Inputs: a service record that relies on the platform repository's record putting a proxy beside every pod; a storage record that relies on an organization record fixing log retention.
- **Template Context: "and no rule of this record or another is restated (**One home**)"**
  - Class: Context that repeats a requirement.
  - Inputs: a token record whose Context repeats another record's clock-skew rule; a migration record whose Context repeats its own R2.
  - It cites the rule where the writer drafts Context.
- **"and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."**
  - Class: a citation that crosses repositories.
  - Inputs: a service citing the platform repository's network-policy rule; a library citing the security repository's key-rotation rule.
- **"Every record the text cites appears under **Related ADRs**, except a retired number …"**
  - Class: a citation the reader cannot follow.
  - Inputs: a Justification citing another record's retry limit; a Negative entry citing the record whose default changes.
  - The retired number is its one exception.
- **One home: "a requirement is stated once, in one rule. Everywhere else, cite it by number (…)"**
  - Class: one requirement written in two places.
  - Inputs: Implementation notes repeating R3's timeout; Consequences quoting a rule of a legacy record that has no numbers.
- **"Where you cite a rule of another record, in any section, name what the rule is about, not what it decides …"**
  - Class: a citation that copies another record's decision.
  - Inputs: a Justification citing another record's retry limit; a Context citing another record's trusted key sources.
- **"In the rule's own record, a section other than **Rules** and Context may say what the rule decides …"**
  - Class: a summary of a rule inside its own record.
  - Inputs: Negative naming the default that R5 changes; an open point asking for R2's count.
  - This gives One home its boundary, so it is a fix.
- **"A restatement drifts." and "A table that summarizes rules holds rule numbers."**
  - These sentences only shorten old text or give the reason.
- **Cite only what the reader needs (the whole bullet)**
  - Class: a citation that changes neither a test nor an approver's understanding.
  - Inputs: a caching record whose Context adds "see also ADR-0040"; a logging rule that adds "ADR-0012 R3 still applies".
  - Quiet input: a rule whose term another record defines.
  - "A rule in force applies …" and "Where a rule reads unclearly …, rewrite the citing rule" belong to the same class, and the same inputs apply.
- **No pointer rules: "Leave it out; where an approver needs the link, give it in the Justification."**
  - Class: a rule that only points.
  - Inputs: "R7. ADR-0091 R3 applies to the admin API"; a rule that repeats another record's rate limit.
- **Drafting checklist additions**
  - Naming **No pointer rules** and **Cite only what the reader needs** is a citation.
  - "Then read every sentence outside **Rules** that cites a rule …" has a class: a self-check of citations outside Rules. Inputs: a Justification citing three neighboring records; a Context citing a record whose number was retired.

Verdict: contains patches

- **"Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."** (Every requirement is a rule)
  - Rule 7, via rule 9: it repeats the condition of One home ("Everywhere else, cite it by number") for Confirmation and Implementation notes instead of only citing it.
  - It already drifts. One home allows a section and a short quote where a record has no numbers, and this sentence does not.
- **"a rule that only repeats a requirement of another rule"** (No pointer rules)
  - Rule 7, via rule 9: it repeats One home's "a requirement is stated once, in one rule".

## Change 2

- **The deleted parenthesis "(a missing image, a peer that does not answer, a wrong credential)"**
  - A deletion needs no class.
- **"The request is a run of that fault on the new mechanism, with its duration and its output."**
  - The only change is a removed clause.
  - Class: a replaced mechanism whose failures were never run.
  - Inputs: a polling loop that replaces `kubectl rollout status`; a Makefile target that replaces a shell build script.
- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**

Verdict: contains patches

- **The three sentences quoted above: "On that fault, count each attempt …", "Count a deadline checked before each attempt …", and "For a later failure, the request adds a deadline …"**
  - Rule 7, via rule 9: each restates `test-authoring` §3, the rule on a change that replaces a mechanism.
  - Two of them copy it word for word. The third carries the same deadline and output requirement.
  - The skill's own preamble also says to cite `test-authoring`'s sections and not restate them. The item should cite that section.

## Change 3

**`SKILL.md`**

- **Goal rule: the new heading, "A maintainer who knows another way …", "A crash, a red build, a typo, or a broken page is its own goal …", and the conditioned *Test***
  - Class: a report where the blocked step may be one route among several.
  - Fires: a request for a chunk-size option when uploading a large file; a question on pinning a transitive dependency.
  - Quiet: a segfault report.
  - This is a boundary, so it is a fix.
- **Ownership: "where more than one could" and "Where the symptom sits in the project's own files … no isolation is owed."**
  - Class: a symptom with only one possible owner.
  - Quiet: a dead docs link; a crash whose trace stops in the project.
  - Fires: a TLS failure seen through a proxy and an HTTP client.
  - This is a boundary.
- **"The nearest hit is the closest item the search returned, one with another symptom included …"**
  - Class: a search that returns only near matches.
  - Inputs: a timeout search that returns a closed report on a different timeout in the same client; a feature search that returns a related proposal.
- **"Where the search found nothing, the report says so only in a slot … with no such slot, the query goes to the hand-over note."**
  - Class: an empty search.
  - Inputs: a GitHub form with a "searched existing issues" field; a mailing list with no such slot.
- **Count: "Where the count produced several reports, or a related report is known, …"**
  - Class: dependencies between reports.
  - Fires: a client and server pair split into two reports.
  - Quiet: one crash report.
  - "A single report with no known relative says nothing about dependencies." only repeats the condition just given. That is noise under rule 1, not a patch.
- **Question 4: "Where the observation shows the expectation by itself, … needs no sentence of its own."**
  - Class: a self-evident expectation.
  - Inputs: a crash; a link that returns 404.
  - The changed weak-grounding example is a swapped example.
- **§6 sources: "wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."**
  - Fires: a report that mixes a user's recording with your own run.
  - Quiet: a report with only your own transcript.
- **Redaction: "Where you changed or removed anything, …"**
  - This gives the rule a boundary.
  - Inputs: a log with a token replaced; a vendor ticket with a renamed service.
  - "and where nothing changed, say nothing" repeats the condition. That is noise under rule 1.
- **Versions: the new heading clause "whose behavior the symptom could depend on" and the rewritten *Test***
  - Class: a layer that cannot affect the outcome.
  - Fires: a crash under one JDK.
  - Quiet: a docs typo.
- **§8, no form: "a defect report opens with the core (§7) …", the reproducer condition, and "A report whose parts fit in a few sentences carries no headings"**
  - Class: a report shorter than its default sections.
  - Inputs: a wrong default in a CLI help text; a broken anchor on a docs page.
- **§11 preamble: "An item applies only where the rule it asks about applies, … skipped, not answered with 'none'"**
  - Class: checklist items that do not apply.
  - Inputs: Ownership on a docs typo; Observation set on a defect that reproduces on demand.
  - This is general.

**References**

- **colleague-message, failing output: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim"**
  - Class: a chat message that links a CI run.
  - Inputs: a red build on main; a failed deploy pipeline.
  - This is a genre reduction, which the table exists to state.
- **colleague-message, Reproducer: the sentence on versions**
  - Class: tool versions in a chat message.
  - Fires: a failure only on one local JDK.
  - Quiet: a test that is red in CI too.
- **request-genre: "what it found goes in the prior-proposals slot below"**
- **request-genre: "Every request carries the first two. Each other slot appears only where its condition holds …"**
- **request-genre: the conditioned slot headings for Who else is blocked, Out of scope, Proposed before, and Alternatives**
- **request-genre: the grounding sentence "the task and what it costs today … with who else has it where you know"**
- **request-genre and project-conventions: dropping the non-goals from the backlog line**
  - Class for these: request slots that do not apply.
  - Inputs: a two-paragraph request for a retry limit by elapsed time; a request for a changed default that costs the project a migration.
- **worked-cases: intro edits and Case 7**
  - Case 7 is an example, not a rule. See the note under the verdict.

Verdict: contains patches

- **"Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none"** (colleague-message, Goal row)
  - Rule 7: it restates the boundary that §3 now carries, where "Holds" would cite it.
  - It already drifts: §3 lists a crash, a red build, a typo, and a broken page.
- **"A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."** (§6)
  - Rule 7: it restates §4's identifier for a documentation defect.
  - It drifts: §4 asks for "the page URL and the version it shows".
- **"what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)"** (§8)
  - Rule 7: it restates the conditions of §5 question 4 and of §6 instead of citing them.
  - The second condition already reads differently from §6's "whose behavior the symptom could depend on".
- **"under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings"** (§8)
- **"A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings"** (request-genre)
  - Rule 7: the two sentences state one new rule twice. Keep one home and cite it from the other.
- **"and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives"** (request-genre)
  - Rule 7: it restates the Alternatives slot's "One kind moves" in the same list, and §3's rule on negative results.
- **"otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says"** (request-genre)
  - Rule 7: it restates §4's rule beside the citation. The old text only cited §4.
- **"its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue"** (§11) and **"ownership, duplicates, and disclosure need no line in it"** (project-conventions)
  - Rule 7: both copies of one rule were changed in the same edit, and they already differ.
- **The conditions added to the Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, and Form checklist items**
  - Rule 7: the new preamble says each rule states its own condition, so these items restate those conditions.
  - The Reproducer item's "whose version could change the outcome" already differs from the §6 heading.

A note on Case 7: §4 ("a typo"), §5, §6, and §8 now draw their examples from one misspelled name, and Case 7 is that same input. Rule 2 asks for examples from unrelated domains. Also, Case 7's bad draft lists exactly the parts that this change's new boundaries remove. If Case 7 reproduces the input of the case behind the change, rule 6 forbids it. Only the author can check that.

## Change 4

- **"A regression test is observed failing on the code before the fix and passing after it."**
  - The only change is a removed clause.
  - Class: a regression test.
  - Inputs: a JUnit test for a negative count the stream should refuse; a pytest test for an off-by-one in pagination.
  - Quiet: a test for a new feature.
- **"A test nobody has seen red is a claim."**
  - Class: a regression test with no red run.
  - Inputs: the same two.
- **"Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."**
  - Class: where the red-run evidence goes.
  - Inputs: a Java fix whose new test CI shows; a Go fix where a reviewer asks for the failing run in review.
  - It cites the skill that owns the description, which is consistent with that skill's Verification slot.
- **§5 row: "No failing run on the base commit, by the author or by a test-first commit"**
  - Class: a regression test never seen red.
  - Inputs: the same two.
- **Checklist: "For a regression test: was it seen red on the base commit (§1)?"**
  - This item only names §1, which is a citation.

Verdict: general change

The edit leaves one contradiction that rule 7 asks to reconcile in the same edit. The §3 table row "A bug fix in a private helper" still has the reviewer check that "the red run on the base commit is in the pull request".
