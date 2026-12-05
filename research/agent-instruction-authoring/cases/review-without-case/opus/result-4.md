## Change 1: `adr-authoring`

**Guarantee of a dependency**
- "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
  - Class: a record whose rule rests on a promise from outside the record. The sentence adds the boundary that the earlier rule lacked.
  - Inputs: a record on certificate trust that relies on a base image's entrypoint; a record on retries that relies on a client library's documented safe retry of `GET`.
  - Fix (rule 4).
- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
  - Class: a guarantee that another record already decides.
  - Inputs: a service record that relies on a platform record's TLS termination at the ingress; a data record that relies on another record's backup retention.
  - Patch: the clause "by what it is about" restates the citation form that **One home** sets. "cite its rule instead (**One home**)" carries the boundary without the copy.

**Template, Context placeholder**
- "No requirement belongs here, and no rule of this record or another is restated (**One home**)."
  - Class: a Context section that paraphrases rules.
  - Inputs: a Context that repeats the token lifetime of R3; a Context that paraphrases another record's retry limit.
  - Passes as a citation. It names **One home** and adds no condition of its own.

**Numbers freeze**
- "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
  - Class: citing a rule across repositories.
  - Inputs: a service repository that cites an organization-wide security record; a library repository that cites the platform team's logging record.
- "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
  - Class: a citation the reader cannot follow.
  - Inputs: a Justification that cites ADR-0031 R4; a Negative that cites a record in another repository.
  - It has one exception, which is a boundary.

**One home**
- "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
  - Class: restated requirements.
  - Inputs: Confirmation that repeats a rule's limit; a Consequences line that paraphrases a rule.
  - This rewords the earlier rule and adds a boundary.
- "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…" and "A restatement drifts."
  - Class: cross-record citations that go stale.
  - Inputs: a Justification that cites another record's retry limit; a Context that cites another record's key rotation.
- "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number, as **Negative**, **Open points**, and **Confirmation** do."
  - Class: sections that have to name a rule's content.
  - Inputs: a Negative that names a changed default; an open point that names the rule it affects.
  - Boundary.
- "A table that summarizes rules holds rule numbers."
  - Rewording only.

**Cite only what the reader needs**
- All five sentences have one class: citations that add no test and no reason.
- Inputs: a Context that ends with "see also ADR-0012"; a rule that ends with "ADR-0040 R2 still applies".
- The first sentence states the condition under which a citation stays, so the rule has its boundary. "A rule in force applies to every change whether or not it is cited" and "rewrite the citing rule rather than adding a citation" hold on the same inputs.

**Every requirement is a rule**
- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
  - Class: a reference to a whole record.
  - Inputs: Implementation notes that say "as ADR-0091 requires"; Confirmation that says "per ADR-0040".
  - Rewording of the old sentence with a citation.

**No pointer rules**
- "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement."
  - Patch: the added clause "only repeats a requirement of another rule" restates **One home**, which already states every requirement once in one rule (rule 7). An agent now has two rules for one sentence.
- "Leave it out; where an approver needs the link, give it in the Justification."
  - Class: pointer rules.
  - Inputs: a rule "R9. ADR-0031 R4 applies to this client."; a rule that points at a sibling record's logging rule.

**Drafting from the user's input**
- The added names in the first sentence are citations.
- "Then read every sentence outside **Rules** that cites a rule, in Context, the Justification, and the Consequences too, against **One home** and **Cite only what the reader needs**."
  - Class: a check before publishing.
  - Inputs: a new record whose Context cites platform records; a rewrite whose Justification cites superseded rules.

Patch sentences:
- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." This restates **One home**'s citation form (rule 7).
- "**No pointer rules**: a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement." The first branch restates **One home** (rule 7).

Verdict: contains patches

## Change 2: `final-review`

- "…on two faults: the one the old mechanism met most often, which its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt waits longest."
  - The examples were deleted. The rest is unchanged.
- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
  - Class: estimating how long a loop takes to fail.
  - Inputs: a deploy script that replaces `kubectl rollout status` with a polling loop; a client that replaces one request with retries.
  - Patch: this is `test-authoring` §3, *A change that replaces a mechanism*, word for word. `final-review`'s own preamble says to cite that skill and not restate it (rule 7).
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
  - Class and inputs as above.
  - Patch: copied from the same paragraph of `test-authoring` §3 (rule 7).
- "The request is a run of that fault on the new mechanism, with its duration and its output."
  - Class: a replacement mechanism that nobody ran on a fault.
  - Inputs: a build target that is replaced; a wait loop that is replaced.
  - Shortened from the old sentence.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
  - Class: a replacement that fails later or prints less.
  - Inputs as above.
  - Patch: it restates `test-authoring` §3, "Where the new one fails later than the old, it gets a deadline that bounds the whole wait…" (rule 7).

Patch sentences:
- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." (rule 7)
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." (rule 7)
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." (rule 7)

The paragraph can cite `test-authoring` §3 for how to count and what is owed, and keep only the request.

Verdict: contains patches

## Change 3: `problem-report-authoring`

**§3 Goal**
- "State the goal where the step you got stuck on may not be the only way to it." The added sentences give it a reason and a condition for absence.
  - Class: reports that state a step without the task.
  - Inputs: a question about streaming rows through a library's API (fires); a CLI crash (quiet).
  - Fix (rule 4).
- The checklist Goal item names the same rule.

**§4 Ownership**
- "…where more than one could…" and "Where the symptom sits in the project's own files, as a typo, a dead link, or a crash whose trace stops in its code, the place the report names is the evidence, and no isolation is owed."
  - Class: isolation demanded where only one owner is possible.
  - Inputs: a TLS failure through a proxy and an HTTP client (fires); a dead link in docs (quiet).
  - Fix.

**§4 Duplicates**
- "The nearest hit is the closest item the search returned, one with another symptom included: the sentence on the difference spares a triager the same search."
  - Class: a search that returns related but different items.
  - Inputs: a tracker search that finds an issue with another stack trace; a mailing-list archive thread about a neighboring option.
- "Where the search found nothing, the report says so only in a slot the form or the genre has for what you searched … with no such slot, the query goes to the hand-over note."
  - Class: null search results in the report.
  - Inputs: a GitHub form with a "searched for" field; a Jira report with no such field.
  - Fix.

**§4 Count**
- "Where the count produced several reports, or a related report is known, each report says what it depends on…" and "A single report with no known relative says nothing about dependencies."
  - Class: dependency statements.
  - Inputs: a client and server protocol pair; a single crash report.
  - Boundary.

**§5 Question 4**
- "Where the observation shows the expectation by itself, as a crash, a misspelled name beside the right one, or a link that returns 404 does, the observation is the grounding and needs no sentence of its own."
  - Class: self-evident expectations.
  - Inputs: a segfault in a parser; a docs link that returns 404.
  - Fix.
- The changed example of a weak grounding is a rewording.

**§6**
- Attribution: "…wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
  - Inputs: a report that mixes a user's log with your own run; a report built only from your own transcript (quiet).
  - Fix.
- Redaction sentence: "Where you changed or removed anything…; where nothing changed, say nothing."
  - Inputs: a vendor ticket with a token removed; a public report on a public library with nothing changed.
  - Fix.
- Versions: "…whose behavior the symptom could depend on." The README example and the changed test go with it.
  - Inputs: a JDBC failure that depends on the driver and the server versions; a typo on a docs page (quiet).
  - Fix.

**§8 No form and no guide**
- "Where there is no form and no guide, a defect report opens with the core (§7)…"
  - Class: defect reports with no template.
  - Inputs: a mailing-list report; an issue in a repository without templates.
- "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); the reproducer, where…"
  - Patch (rule 7): the grounding condition and the version condition copy §5 question 4 and §6 in new words. The version wording already differs from §6's "whose behavior the symptom could depend on". The reproducer condition has no other home, so it stays. The other two can be "where §5 question 4 asks for it" and "where §6 asks for it".
- "A report whose parts fit in a few sentences carries no headings: a misspelled name in a document is a title and two sentences…"
  - Class: headings on short reports.
  - Inputs: a dead link in docs; a wrong default in an option table.
- "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
  - Patch (rule 7): for a request this restates the new opening paragraph of "The slots" in `references/request-genre.md`.

**§11 Opening paragraph**
- "An item applies only where the rule it asks about applies…; an item whose condition the draft does not meet is skipped, not answered with 'none'."
  - Class: checklists answered on every input.
  - Inputs: a support ticket; a backlog item.
  - Fix.
- "An item that applies is answered by pointing at a sentence…, or by naming the finding" and "they go in the review or the hand-over note…"
  - Rewording.
- "…an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue."
  - Class: self-filed issues.
  - Inputs: an issue for a flaky test you will fix; an issue for a docs typo you will fix.
  - Patch (rule 7): `references/project-conventions.md` now carries the same rule ("ownership, duplicates, and disclosure need no line in it"). This change edits both copies.
- The other checklist items (Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, Form, Request) name their rules with the rules' new conditions. Read as citations, they pass.

**`references/colleague-message.md`**
- Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."
  - Patch (rule 7): it restates the condition and the crash/red-build examples that §3 now carries. "Holds" alone cites the rule.
- Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
  - Class: chat messages backed by a CI link.
  - Inputs: a red CI job; a failed deploy job log.
  - It changes how the trim rule applies to a chat message, which is this table's job. Note that the trim rule is §7's *Paste the output that carries the claim*, not §6's, so the clause sits in the wrong row.
- Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."
  - Patch (rule 7): it copies §6's version condition into a row that names another rule. Before this change, the table's "a rule not listed lapses" left versions out entirely, so the clause also widens the colleague form.

**`references/project-conventions.md`**
- "…for a request, the acceptance criterion, the slot a backlog item most often lacks."
  - Class: backlog requests.
  - Inputs: a feature item in a Jira backlog; a GitLab issue for an internal tool.
  - Patch (rule 7): `references/request-genre.md`, "A request in a team's own backlog", states the same thing, and this change edits both copies.
- "…ownership, duplicates, and disclosure need no line in it."
  - This is the pair copy of §11 above.

**`references/request-genre.md`**
- "the duplicate search by finding whether someone asked before; what it found goes in the prior-proposals slot below."
  - Rewording.
- "Every request carries the first two. Each other slot appears only where its condition holds, and a two-paragraph request often needs none of them."
  - Class: slots filled on every request.
  - Inputs: a one-option request to a CLI; a request to change a library default.
  - Fix.
- "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
  - The heading clause passes.
  - Patch (rule 7): the final clause restates §3's negative-result rule and this file's own Alternatives slot.
- Who else is blocked: the new heading condition and the two "Where…" sentences.
  - Inputs: a request that adds a dependency to a library; a request for a log line in an internal service (quiet).
  - Fix.
- Out of scope: conditioned.
  - Inputs: a request for one new flag that a maintainer could read as a redesign; a typo-level request (quiet).
  - Fix.
- Prior proposals: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
  - Patch (rule 7): it cites §4 and restates its condition.
- Alternatives: "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says."
  - Patch (rule 7): it restates §3 and has already drifted from it. §3 still says "under a heading or in a sentence".
- Grounding: "the grounding is then the task and what it costs today, stated as such, with who else has it where you know."
  - Inputs: a new capability in a build tool; a new export format in a library.
  - Rewording with a boundary.
- Backlog: "the acceptance criterion is the one a backlog item most often lacks."
  - This is the pair copy noted under `project-conventions.md`.

**`references/worked-cases.md`**
- The changed opening paragraph and case 7 have one class: a report padded past its core.
  - Inputs: a dead link on a docs page; a wrong default in an option table.
- Not a patch under rule 9, but rule 2 applies: the misspelled-name example now appears in §5 question 4, the §6 version rule, §8, and case 7. Four rules on one example can teach the agent that their boundaries are about documentation typos. Draw the §6 and §8 examples from other inputs.

Patch sentences:
- §8: "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …" (rule 7)
- §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." (rule 7)
- §11: "…its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." It duplicates `project-conventions.md` "…ownership, duplicates, and disclosure need no line in it." (rule 7)
- `colleague-message.md`, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none" (rule 7)
- `colleague-message.md`, Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not" (rule 7)
- `project-conventions.md`: "…for a request, the acceptance criterion, the slot a backlog item most often lacks." It duplicates `request-genre.md` "…the acceptance criterion is the one a backlog item most often lacks." (rule 7)
- `request-genre.md`: "…and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." (rule 7)
- `request-genre.md`: "…otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." (rule 7)
- `request-genre.md`: "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." (rule 7; it has already drifted from §3)

Verdict: contains patches

## Change 4: `test-authoring`

- "A regression test is observed failing on the code before the fix and passing after it."
  - Shortened from the old sentence.
- "Check that the failure on the base commit names the bug's symptom, not a missing symbol."
  - Moved, unchanged.
- "A test nobody has seen red is a claim."
  - Class: regression tests whose failure nobody observed.
  - Inputs: a pytest test added with a parser fix; a Go test added with a fix to a client's retry logic.
- "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."
  - Class: where the evidence of a red run goes.
  - Inputs: a Java bug fix whose description follows the default that `change-description-authoring` leaves unstated; a JavaScript fix where the reviewer asks for the failing output.
  - It hands the description to the skill that owns it and resolves the earlier contradiction with that skill's Verification rule (rule 7). The second clause bounds when evidence is produced.
- §5 row: "No failing run on the base commit, by the author or by a test-first commit"
  - Class and inputs as above.
  - Rewording that drops the pull-request condition.
- §11 item: "For a regression test: was it seen red on the base commit (§1)?"
  - The clause about the pull request was deleted.

One leftover outside the diff: the §3 table row "A bug fix in a private helper" still has the reviewer check "the red run on the base commit is in the pull request". That contradicts the new §1 sentence, and rule 7 asks for both to be reconciled in the same edit. No sentence in the diff is a patch.

Verdict: general change
