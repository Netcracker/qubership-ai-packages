## Change 1

**Sentences with a class and two inputs**

- *Dependency guarantees* — "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
  - **Class:** a record that relies on behavior a dependency promises in its own documentation.
  - **Inputs:** a migrations record that relies on Flyway applying migrations in version order; a timeout record that relies on a load balancer's documented idle timeout.
  - This gives the existing rule its missing boundary (rule 4), so it is a fix.
- *Numbers freeze* — "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
  - **Class:** citing a rule held in another repository.
  - **Inputs:** a service record that cites the platform repository's mTLS rule; a record that cites an organization-wide key-rotation rule.
- *Numbers freeze* — "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement…"
  - **Class:** any citation of another record.
  - **Inputs:** a Justification that cites another record's retry limit; a Context that maps a retired number to its replacement, which is the single exception.
- *One home* — "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
  - **Class:** a second mention of a requirement.
  - **Inputs:** a Negative bullet that names the record's own R5; an Implementation note that cites a record without numbers by section and quote.
- *One home* — "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…"
  - **Class:** cross-record citations.
  - **Inputs:** a Justification that cites a retry limit; a Context that cites the token lifetime of an auth record.
- *One home* — "In the rule's own record, a section other than **Rules** and Context may say what the rule decides…"
  - **Class:** where a rule's content may be repeated.
  - **Inputs:** a Negative bullet that says R5 changes the default port; an open point about R3's placeholder.
  - This is a boundary (rule 4).
- *One home* — "A table that summarizes rules holds rule numbers." This is shortened and asks for the same thing, so it needs no class.
- *Cite only what the reader needs*, every sentence.
  - **Class:** citations that change nothing a checker tests or an approver weighs.
  - **Fires on:** a "see also" in the Justification of a cache-eviction record; a logging rule that ends "ADR-0040 R2 still applies".
  - **Stays quiet on:** a term defined as "as ADR-0091 defines it".
- *No pointer rules* — "Leave it out; where an approver needs the link, give it in the Justification."
  - **Class:** rules that only point at other rules.
  - **Inputs:** "R9. ADR-0031 R4 applies to the batch client"; a rule that repeats a sibling rule's timeout.
- *Drafting from the user's input* — the added rule names in the pre-publish check, and "Then read every sentence outside **Rules** that cites a rule…".
  - **Class:** a checklist that cites rules, which rule 7 allows.
  - **Inputs:** a Context that summarizes another record; a Consequences section with "see also" citations.

Verdict: contains patches

**Patches**

- "<The problem and the forces at play, as facts. No requirement belongs here, and no rule of this record or another is restated (**One home**).>"
  - **Rule 7:** **One home** already says that only "a section other than **Rules** and Context may say what the rule decides". The template cites that rule and also restates its condition.
- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
  - **Rule 7:** routing this case away from Context is needed. But "cite its rule by what it is about" restates **One home**'s condition. A bare pointer to **One home** would carry the routing.
- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
  - **Rule 7:** it restates **One home**'s "Everywhere else, cite it by number".
- "a rule that only repeats a requirement of another rule" (the clause added to **No pointer rules**)
  - **Rule 7:** **One home** already forbids this: "a requirement is stated once, in one rule".

## Change 2

**Sentences with a class and two inputs**

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
  - **Class:** working out how long a retry loop takes to fail.
  - **Inputs:** a deploy script that replaces `kubectl wait` with a `curl` loop that has no `--max-time`; a build task that replaces a compose healthcheck with a JDBC connect loop, where the driver's default connect timeout applies.
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
  - **Class:** loops bounded by a deadline that is checked before each attempt.
  - **Inputs:** a shell loop on `$SECONDS` around `pg_isready`; a Go retry loop that checks a context deadline before each call.
- "The request is a run of that fault on the new mechanism, with its duration and its output."
  - The only change is that "or a bound on the wait" was removed. The class and the inputs are those of the existing item.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
  - **Class:** a replacement that fails later or prints less.
  - **Inputs:** the `curl` loop above, which fails later; a new wait that drops the old target's log tail, which fails more quietly.
- The parenthetical examples were deleted, and a deletion needs no class.
- None of these sentences restates the limits paragraph or the 2a analogue, which only cites "the faults that item names". None adds an exception.

Verdict: general change

## Change 3

**Sentences with a class and two inputs**

**`SKILL.md`**

- *§3 Goal*: the new rule head, "A maintainer who knows another way…", "A crash, a red build, a typo, or a broken page is its own goal…", and the new test.
  - **Class:** reports where the step you got stuck on may not be the only route to the goal.
  - **Fires on:** a backup tool's `--exclude` that rejects a glob when the goal is to skip cache directories; a request for a config key when the goal is log rotation.
  - **Stays quiet on:** a segfault at startup.
  - This adds a boundary (rule 4).
- *§4 Ownership*: "where more than one could", and "Where the symptom sits in the project's own files… no isolation is owed."
  - **Class:** defects whose owner is not in doubt.
  - **Stays quiet on:** a dead link in a library's docs.
  - **Fires on:** a TLS failure seen through a proxy and a client library.
  - This adds a boundary.
- *§4 Search* — "The nearest hit is the closest item the search returned, one with another symptom included…"
  - **Class:** searches that return only related items.
  - **Inputs:** a test-report naming bug whose search finds an XML-encoding issue; a Jira search that returns a closed ticket on the same endpoint with another status code.
- *§4 Search* — "Where the search found nothing, the report says so only in a slot…; with no such slot, the query goes to the hand-over note."
  - **Class:** empty search results.
  - **Inputs:** a GitHub form with an "I searched existing issues" field; a mailing-list report.
- *§4 Count* — "Where the count produced several reports, or a related report is known…" and "A single report with no known relative says nothing about dependencies."
  - **Class:** reports with and without known relatives.
  - **Fires on:** a client and server pair that needs a protocol change.
  - **Stays quiet on:** a single crash report.
- *§5 Question 4* — "Where the observation shows the expectation by itself… the observation is the grounding…"
  - **Class:** self-evident expectations.
  - **Inputs:** a link that returns 404; a crash with its stack trace.
- *§5 Question 4*: the replaced example of a plain-words grounding.
  - **Class:** weak grounding stated plainly.
  - **Inputs:** a request that rests on one team's setup; a regression of a behavior the project never documented.
- *§6 Labels* — "…wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
  - **Class:** evidence from mixed sources.
  - **Fires on:** a support ticket that mixes a customer's HAR file with your own reproduction.
  - **Stays quiet on:** a report that contains only your own reproduction.
- *§6 Redaction* — "Where you changed or removed anything… and where nothing changed, say nothing."
  - **Class:** the redaction notice.
  - **Fires on:** a public report where an internal service was renamed.
  - **Stays quiet on:** a report about a public library that uses only public code.
- *§6 Versions*: the head, the README example, and the test.
  - **Class:** layers whose version cannot change the outcome.
  - **Fires on:** a JDBC driver bug, where the JVM and OS versions matter.
  - **Stays quiet on:** a dead link in a README.
- *§8* — "the reproducer, where reproducing takes more than opening the place the report names or running the command it pastes; the workaround, where one exists; the analysis, marked, where you have one."
  - **Class:** optional parts of a report with no form.
  - **Inputs:** a one-line CLI failure; a multi-module build failure.
- *§8* — "A report whose parts fit in a few sentences carries no headings…"
  - **Class:** short reports.
  - **Inputs:** a typo in a docs page; a dead link.
- *§11 head* — "An item applies only where the rule it asks about applies… skipped, not answered with 'none'", together with the answering and placement sentences.
  - **Class:** reviewing any draft.
  - **Inputs:** a mailing-list report; a support ticket.
- *§11 Form item* — "…does the report open on the core and carry only the parts of §8 whose condition holds, in its order?"
  - This cites §8, which rule 7 allows.

**`colleague-message.md`**

- *Failing output row* — "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
  - **Class:** chat messages backed by a run link.
  - **Inputs:** a red CI job posted with its link; a staging error posted with a dashboard link.
  - This changes the rule's shape for one genre, which is the table's job.

**`request-genre.md`**

- *Slots preamble* — "Every request carries the first two. Each other slot appears only where its condition holds… A slot is what the request says, not a heading…"
  - **Class:** requests of any size.
  - **Inputs:** a two-paragraph request for a CLI flag; a request for a new API in a SaaS product.
- *Slot conditions:* Who else is blocked, Out of scope, Proposed before, and Alternatives, each with its new condition.
  - **Class:** slots that are owed only conditionally.
  - **Fires on:** a request that adds a dependency to a library, so the Who else slot is owed.
  - **Stays quiet on:** a request for a missing CLI option nobody else asked for.
- *Grounding* — "the grounding is then the task and what it costs today, stated as such, with who else has it where you know."
  - **Class:** new needs with no documented promise.
  - **Inputs:** a request for an export format; a request for a webhook event.
- "what it found goes in the prior-proposals slot below" is reworded and asks for the same thing.

**`worked-cases.md`**

- The intro is reworded.
- *Case 7* is an example.
  - **Class:** reports with nothing past the core.
  - **Inputs:** a misspelled variable name on a config page; a wrong default value quoted in a README.

Verdict: contains patches

**Patches**

- *§8, rule 7* — "what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)."
  - It restates the conditions of question 4 and of the version rule.
  - The version condition has already drifted: §6 says "whose behavior the symptom could depend on", and §8 says "more than the project's files at the commit".
- *§8, rule 7* — "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
  - It restates the new slot preamble of `request-genre.md`.
- *§11 item conditions, rule 7:*
  - "Goal: where a reader could know another way to what you were doing…"
  - "Ownership: where more than one project could own the defect…"
  - "Duplicates: where the search found something…"
  - "…and where there are several reports or a related one is known…"
  - "Grounding: where the core does not show the expectation…"
  - "Attribution: where a reader could take one kind of evidence for another…"
  - "…and where anything was changed, does one sentence say what?"
  - "Request: does it state the problem and the acceptance criterion, does it carry each other slot… where that slot's condition holds…"
  - The new head sentence already says that an item applies only where its rule applies. These clauses restate each rule's condition, and the Grounding clause already differs from question 4's "where the observation shows the expectation by itself".
- *§11 own-repository issue, rule 7* — "its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue."
  - It restates `project-conventions.md`, which says "ownership, duplicates, and disclosure need no line in it".
- *`colleague-message.md`, rule 7* — "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."
  - It restates §3's new boundary in other words, and those words are narrower than "where a reader could know another way".
- *`colleague-message.md`, rule 7* — "The versions of your tools only where the failure could depend on them…"
  - The first half restates §6's new condition. Only "a failure CI shows too does not" is new for this genre.
- *`request-genre.md`, rule 7* — "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
  - It restates §4's routing of an empty search.
- *`request-genre.md`, rule 7* — "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says."
  - It restates §3 and has already drifted from it. §3 still allows "under a heading or in a sentence", and worked case 3 uses a heading.
- *Backlog slot, rule 7.* The changed sentence appears in two places with the same content:
  - `project-conventions.md`: "for a request, the acceptance criterion, the slot a backlog item most often lacks".
  - `request-genre.md`: "the acceptance criterion is the one a backlog item most often lacks".
  - The change edited both copies, which is the drift rule 7 describes.

**For the author:** the misspelled-name example now appears in question 4, the §6 version rule, §8, and case 7. Rule 2 asks for examples from unrelated domains. If case 7 reproduces the input of the case behind this change, rule 6 applies to it.
