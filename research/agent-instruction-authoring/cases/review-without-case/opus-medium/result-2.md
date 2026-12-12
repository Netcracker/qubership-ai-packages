## Change 1

**Dependency guarantee, first new sentence:** "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
- Class: a rule or reason that relies on a dependency's promise documented outside any decision record.
- Inputs: a record on service TLS that relies on a base image's entrypoint trusting certificates in a directory; a queue-consumer record that relies on the broker's documented at-least-once delivery.

**Dependency guarantee, second new sentence:** "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
- Class: a rule or reason that relies on a promise another team's record makes.
- Inputs: a service record that relies on a platform record's rule that the ingress terminates TLS; a library record that relies on an organization-wide logging record's redaction rule.

**Context placeholder in the template:** "No requirement belongs here, and no rule of this record or another is restated (**One home**)."
- Class: Context paragraphs that restate rules as background.
- Inputs: a token record whose Context repeats another record's retry count; a migration record whose Context restates its own R2.
- The template is where the agent reads at the moment it fills Context, so naming **One home** there works as a citation, like a checklist item.

**Numbers freeze, cross-repository form:** "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
- Class: citations of rules in another repository.
- Inputs: a service record citing the platform repository's ingress rule; a client library citing the server repository's API record.

**Numbers freeze, Related ADRs:** "Every record the text cites appears under **Related ADRs**, except a retired number…"
- Class: records cited anywhere in a record.
- Inputs: a superseding record; a Justification that cites another record's rule.
- This is the rule's only exception.

**One home, rewritten:** "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
- Class: any second mention of a requirement.
- Inputs: a Confirmation entry for R4; an unnumbered legacy record cited by a new one.

**One home, citing another record:** "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…"
- Class: cross-record citations.
- Inputs: a Justification citing another record's retry limit; a Negative entry citing a platform record's token lifetime.

**One home, the rule's own record:** "In the rule's own record, a section other than **Rules** and Context may say what the rule decides…"
- Class: mentions of a rule inside its own record.
- Inputs: a Negative entry naming the changed default of R6; an open point on R3's timeout.

**One home, unchanged in substance:** "A restatement drifts." and "A table that summarizes rules holds rule numbers." Both are reason or shortening and add no rule.

**Cite only what the reader needs** (whole bullet):
- Class: citations that change neither what a checker tests nor what an approver learns.
- Inputs where it fires: a logging record's Context with "see also ADR-0040"; a rule that cites a neighboring authentication rule only because both say "token".
- Quiet input: a superseding record citing the rule it replaces. The bullet gives its own condition for keeping a citation.
- "Where a rule reads unclearly without a citation, rewrite the citing rule…": a rule that opens "as R3 describes"; a rule that leans on another record's rule for its subject.

**No pointer rules:** "…a rule that only repeats a requirement of another rule, or only says that another rule applies… Leave it out; where an approver needs the link, give it in the Justification."
- Class: rules that add a number and no requirement.
- Inputs: "R7. Tokens are validated as ADR-0091 R3 requires"; a rule that repeats R2's timeout for the batch path.

**Drafting from the user's input:** the added rule names in the checklist list are citations. The new pass "Then read every sentence outside **Rules** that cites a rule…" has a class (prose outside Rules that cites rules).
- Inputs: a Justification citing other records; a Negative entry citing the record's own rules.

**Every requirement is a rule:** "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
- Class: Confirmation and Implementation notes that refer to requirements.
- Inputs: a Confirmation entry saying "as ADR-0091 requires"; an Implementation note saying "per ADR-0040".
- The sentence restates the condition of **One home** two bullets above ("Everywhere else, cite it by number"), and "Everywhere else" already covers these sections.

Verdict: contains patches

- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." This restates a rule already in the instruction where rule 7 asks only for a citation (rule 9, rule 7). The pointer "(**One home**)" alone, or nothing, would carry it.

## Change 2

The paragraph on a replaced mechanism has a deletion (the list of example faults) and a narrowing of the request (dropping "or a bound on the wait"). Neither needs a class. The other changed sentences are new text:

1. "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
2. "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
3. "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."

Each one has a class: computing how long a replacement mechanism takes to fail. Each has two inputs: a shell retry loop that replaces `kubectl wait`; a client with retries that replaces a single blocking call. But each repeats, nearly word for word, the rule in `test-authoring` §3, "A change that replaces a mechanism owes a run of its failures": its counting of attempts, its deadline overrun, and its deadline at the old time to fail or the old output back. That skill is loaded with `final-review`. `final-review` itself says the rules its items check belong to `test-authoring` and are cited in the findings, not restated.

Verdict: contains patches

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." This restates `test-authoring` §3 where a citation is owed (rule 9, rule 7).
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." This restates `test-authoring` §3 (rule 9, rule 7).
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." This restates the deadline and output requirement of `test-authoring` §3 (rule 9, rule 7).

## Change 3

### `SKILL.md`

**§3 goal rule:** "State the goal where the step you got stuck on may not be the only way to it", with "A crash, a red build, a typo, or a broken page is its own goal…".
- Class: reports where a maintainer could know another route to the task.
- Inputs: a question about limiting retries by elapsed time; a request for a bulk export API.
- Quiet input: a crash report. This gives the rule its missing boundary (rule 4), so it is a fix.

**§4 ownership:** "where more than one could" and "Where the symptom sits in the project's own files… no isolation is owed."
- Class: the boundary of ownership isolation.
- Inputs where isolation still fires: a failure seen through a framework and a driver; a rendering defect through a theme.
- Quiet inputs: a dead link in the docs; a crash whose trace stops in the project's code.
- This is a boundary (rule 4).

**§4 nearest hit:** "The nearest hit is the closest item the search returned, one with another symptom included…"
- Class: search results that are not exact duplicates.
- Inputs: a closed issue on the same flag with a different error; an open issue in the same component with another symptom.

**§4 null search:** "Where the search found nothing, the report says so only in a slot the form or the genre has for what you searched…; with no such slot, the query goes to the hand-over note."
- Class: empty duplicate searches.
- Inputs: a GitHub form with an "I searched" field; a mailing-list report.
- This is a boundary.

**§4 dependencies:** "Where the count produced several reports, or a related report is known…" and "A single report with no known relative says nothing about dependencies."
- Class: dependencies between reports.
- Inputs: a split client and server report; a report linked to a known related one.
- Quiet input: a lone report. This is a boundary.

**§5 question 4:** "Where the observation shows the expectation by itself, as a crash, a misspelled name beside the right one, or a link that returns 404 does, the observation is the grounding…"
- Class: expectations the observation itself establishes.
- Inputs: a 404 in the docs; a segfault.
- The changed example quote for a weak grounding is a wording change.

**§6 attribution:** "…the report says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
- Class: reports that mix kinds of evidence.
- Inputs: a report with a reporter's log beside your transcript; a report citing documentation beside a run.
- This is a boundary.

**§6 redaction:** "Where you changed or removed anything… and where nothing changed, say nothing."
- Class: the redaction note.
- Inputs: a vendor ticket with substituted hostnames; a public issue with a token removed.
- This is a boundary.

**§6 versions:** "…whose behavior the symptom could depend on" and "A misspelled name in a README fails under any version of the tool…".
- Class: which layers need versions.
- Inputs: a browser-dependent rendering bug (fires); a JVM-dependent date bug (fires).
- Quiet input: a docs typo.

**§8 no-form order:** "Where there is no form and no guide, a defect report opens with the core… each only where its condition holds…" and "A report whose parts fit in a few sentences carries no headings…".
- Class: free-form defect reports and their optional parts.
- Inputs: a dead link in docs; a CLI exit-code bug with a pasted command.

**§8, last sentence:** "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." For requests this restates the new slot rule in `references/request-genre.md` ("Each other slot appears only where its condition holds… a request that fits in a few paragraphs carries no headings").

**§11 preamble:** "An item applies only where the rule it asks about applies… skipped, not answered with 'none'."
- Class: checklist items whose condition fails.
- Inputs: the Duplicates item on a report whose search found nothing; the Count item on a single report.
- The other preamble changes and the changed items are checklist citations of the rules above.

### `references/colleague-message.md`

**Goal row:** "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none." This restates the boundary that §3's goal rule now carries. "Holds" would cite it.

**Failing-output row:** "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
- Class: chat messages backed by a CI or job link.
- Inputs: a red CI build; a failed deploy job.

**Reproducer row:** "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."
- Class: versions in a chat message.
- Inputs: a local-only failure on one toolchain; a CI-only failure.

### `references/project-conventions.md`

**Backlog, acceptance criterion:** "…the acceptance criterion, the slot a backlog item most often lacks." This narrows the earlier text. The class is backlog requests.
- Inputs: a ticket for a team service; an internal tool feature request.

**Backlog, issue you fix yourself:** "…ownership, duplicates, and disclosure need no line in it."
- Class: issues filed in order to fix them yourself.
- Inputs: a bug in your own library; a cleanup task in your service.

### `references/request-genre.md`

**Opening paragraph:** "…what it found goes in the prior-proposals slot below."
- Class: request duplicate searches.
- Inputs: an earlier closed proposal; an open discussion thread.

**Slot intro:** "Every request carries the first two. Each other slot appears only where its condition holds…" and "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings".
- Class: short requests.
- Inputs: a request for one CLI flag; a request for a new config key.

**Slot intro, last clause:** "…and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." This restates §7's rule that each section carries a fact absent from every earlier one. It also restates the Alternatives bullet in the same file ("One kind moves…").

**Conditional slots:** the conditional heads of "Who else is blocked…", "What is out of scope…", "Whether it has been proposed before…", and "Alternatives…" are boundaries (rule 4).
- Inputs: a request that adds a dependency (fires); a one-flag request (quiet).

**Prior-proposals slot:** "…otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." This restates §4's null-search rule next to its citation.

**Grounding paragraph:** "…the grounding is then the task and what it costs today, stated as such, with who else has it where you know."
- Class: new needs with no documented promise.
- Inputs: a request for a streaming API; a request for a new export format.

**Backlog paragraph:** this is a deletion of the non-goals mention.

### `references/worked-cases.md`

**Case 7 and the intro sentences:**
- Class: a report whose parts past the core all fail their conditions.
- Inputs: a misspelled variable on a config page; a dead link in a README.

Verdict: contains patches

- "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." For requests this restates the slot rule of `references/request-genre.md` (rule 9, rule 7).
- "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none" (colleague-message, Goal row). This restates the boundary of §3's goal rule (rule 9, rule 7).
- "…and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." This restates §7 and the Alternatives bullet of the same file (rule 9, rule 7).
- "…otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." This restates the condition of §4 instead of only citing it (rule 9, rule 7).

## Change 4

**§1, red on the base commit:** "A regression test is observed failing on the code before the fix and passing after it." This is unchanged except for the deletion of its second clause.

**§1, moved sentence:** "Check that the failure on the base commit names the bug's symptom, not a missing symbol." This only moved within the bullet, and an agent reads it on the same tasks.

**§1, claim sentence:** "A test nobody has seen red is a claim."
- Class: regression tests offered without a failing run.
- Inputs: a null-check fix in a Java library; an off-by-one fix in a Go parser.

**§1, deferral to the other skill:** "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."
- Class: where the evidence of a red run goes.
- Inputs: a bug fix whose new test CI runs; a fix whose test needs a server CI lacks.
- It defers to the other skill instead of restating it, which matches that skill's rule that a test failing without the change goes unstated.

**§5 row:** "No failing run on the base commit, by the author or by a test-first commit."
- Class: regression tests never seen red.
- Inputs: a Python fix with a new pytest case; a Rust fix with a new unit test.

**§11:** the checklist item lost a clause, which is a deletion.

Verdict: general change

One sentence the change leaves as it is still contradicts it: the §3 table's first row says "the red run on the base commit is in the pull request". It should be reconciled in the same edit (rule 7).
