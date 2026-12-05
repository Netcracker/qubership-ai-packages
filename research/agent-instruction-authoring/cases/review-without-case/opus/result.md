## Change 1

Each added or changed sentence, with its class and two inputs:

- "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
  - **Class:** a rule that relies on a promise documented outside any decision record.
  - **Inputs:** (1) a connection-pool record that relies on the JDBC driver's documented reconnect behavior. (2) A log-shipping record that relies on the platform log agent's documented at-least-once delivery.
- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
  - **Class:** a rule that relies on what another record decided. This is the missing boundary of the sentence before it, and it cites **One home** without restating it.
  - **Inputs:** (1) a service record that relies on the platform repository's record on mTLS between pods. (2) A schema-migration record that relies on another record's rule on backward-compatible migrations.
- Template Context: "No requirement belongs here, and no rule of this record or another is restated (**One home**)."
  - **Class:** a Context section that repeats a rule. It cites the rule by name in the place the writer reads while drafting.
  - **Inputs:** (1) a PostgreSQL record whose Context repeats a data-classification record's retention rule. (2) A pagination record whose Context previews the page limit in its own R2.
- "and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
  - **Class:** citations across repositories.
  - **Inputs:** (1) a service repository that cites an organization-wide security record. (2) A frontend repository that cites a backend API record.
- "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
  - **Class:** a cited record that a reader cannot reach from the metadata. The rule has one exception.
  - **Inputs:** (1) a Justification that cites ADR-0040 without linking it. (2) A Negative section that cites a record in another repository.
- "**One home**: a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
  - **Class:** a requirement stated in more than one place.
  - **Inputs:** (1) Implementation notes that repeat R3. (2) A citation of an older record that has no rule numbers.
- "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides: …"
  - **Class:** a cross-record citation that carries a copy of the other record's value.
  - **Inputs:** (1) a Justification that quotes another record's timeout. (2) A Negative section that quotes another record's retention period.
- "A restatement drifts." This is the reason for the rule and applies to the same two inputs.
- "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number, as **Negative**, **Open points**, and **Confirmation** do."
  - **Class:** a summary of a rule inside its own record. It is the rule's single exception.
  - **Inputs:** (1) a Negative entry saying that R4 drops TLS 1.1. (2) An open point that asks for the value R2 needs.
- "A table that summarizes rules holds rule numbers." This is a rewording that changes nothing the rule asks, so it needs no class.
- "**Cite only what the reader needs**", all of its sentences:
  - **Class:** citations that change no check and give no reason or cost.
  - **Inputs:** (1) a "see also ADR-0031" in a caching record. (2) A Consequences line reminding the reader that the logging record still applies to a new endpoint.
  - **Where it stays quiet:** a rule that needs another record's term to be checkable keeps its citation.
  - "Where a rule reads unclearly without a citation, rewrite the citing rule": (1) a rule that reads "as ADR-0091 R7 requires" to set its scope. (2) A rule whose subject only another record defines.
- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
  - **Class:** Confirmation or Implementation notes pointing at a whole record.
  - **Inputs:** (1) a Confirmation entry that reads "as ADR-0091 states". (2) Implementation notes that say "follow the logging ADR".
- "**No pointer rules**: a rule that only repeats a requirement of another rule, …"
  - **Class:** a rule that adds a number and no requirement.
  - **Inputs:** (1) an R9 that repeats R3 under another topic. (2) A rule that copies another record's rule.
- "Leave it out; where an approver needs the link, give it in the Justification."
  - **Inputs:** the same two.
- Drafting checklist: the added rule names are citations. "Then read every sentence outside **Rules** that cites a rule, …"
  - **Class:** checking citations outside Rules.
  - **Inputs:** (1) a Context that restates another record's rule. (2) A Justification that carries a "see also".

Every sentence has a class and two inputs. None restates a rule: each one that touches **One home** cites it. None adds a third exception.

Verdict: general change

## Change 2

- The deleted example list "(a missing image, a peer that does not answer, a wrong credential)" is a deletion and needs no class.
- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
  - **Class:** the worst-case time to fail of a wait loop.
  - **Inputs:** (1) a shell loop of `curl` calls with no `--max-time` that replaces `kubectl rollout status`. (2) A Java retry loop around a socket connect that replaces a single blocking connect.
  - **Where it stays quiet:** a replaced mechanism that does not loop, because "that fault" exists only for a loop.
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
  - **Class:** a deadline checked only between attempts.
  - **Inputs:** (1) a bash `while [ $SECONDS -lt $deadline ]` loop around a health probe. (2) A Python loop that checks `time.monotonic()` before each database connect.
- "The request is a run of that fault on the new mechanism, with its duration and its output." This narrows the old request by removing "or a bound on the wait".
  - **Class:** evidence for a replaced mechanism.
  - **Inputs:** the two above.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
  - **Class:** a replacement that fails later or prints less, without a sentence that accepts it.
  - **Inputs:** (1) a deploy step that now polls for 10 minutes where the old one failed in 2. (2) A retrying HTTP client that swallows the error text the old client printed.

Every sentence has a class and two inputs. None restates a rule or adds an exception.

Verdict: general change

## Change 3

These added or changed sentences have a class and two inputs:

- §3 Goal, its heading, reason, boundary ("A crash, a red build, a typo, or a broken page is its own goal…"), and test.
  - **Class:** a report where the step may not be the only way to the task. The boundary is the rule's missing boundary under rule 4.
  - **Inputs:** (1) a question about routing a CLI through a proxy with an environment variable. (2) A request to export a report when only the API for one format was tried.
  - **Where it stays quiet:** a segfault on startup.
- §4 Ownership, "where more than one could", and "Where the symptom sits in the project's own files, … no isolation is owed."
  - **Class:** a defect with a single possible owner.
  - **Inputs:** (1) a dead link in a project's docs. (2) A stack trace that stops in the project's parser.
- §4 Search, "The nearest hit is the closest item the search returned, one with another symptom included: …"
  - **Class:** a search that returns related but different items.
  - **Inputs:** (1) a closed GitHub issue with a different stack trace. (2) A list thread about a neighboring option.
- §4 Search, "Where the search found nothing, the report says so only in a slot …; with no such slot, the query goes to the hand-over note."
  - **Class:** a null search result.
  - **Inputs:** (1) a Jira form with a "searched for" field. (2) A mailing-list report with no such slot.
- §4 Count, "Where the count produced several reports, or a related report is known, …" and "A single report with no known relative says nothing about dependencies."
  - **Class:** dependency statements between reports. This gives the rule its boundary.
  - **Inputs:** (1) a client and server pair for a protocol change. (2) A report that links a known related issue.
- §5 question 4, "Where the observation shows the expectation by itself, … needs no sentence of its own."
  - **Class:** a self-evident expectation.
  - **Inputs:** (1) a crash. (2) A link that returns 404.
- §5 question 4, the new plain-words example "nothing in the documentation promises this; it rests on our own setup".
  - **Class:** a weak grounding.
  - **Inputs:** (1) an undocumented default someone relied on. (2) A preference for one output format.
- §6 Every claim, "wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label".
  - **Inputs:** (1) a report that mixes a colleague's log with your own run. (2) A report built only from your own transcript, where the rule stays quiet.
- §6 Redaction, "Where you changed or removed anything, … and where nothing changed, say nothing."
  - **Inputs:** (1) a log with a bearer token removed. (2) A public reproducer with nothing private in it, where the rule stays quiet.
- §6 Version, "whose behavior the symptom could depend on", the README example, and the changed test.
  - **Class:** layers that cannot change the outcome.
  - **Inputs:** (1) a typo in docs. (2) A broken anchor on a hosted page.
- §8 no-form order: "a defect report opens with the core (§7)", the reproducer condition "where reproducing takes more than opening the place the report names or running the command it pastes", and "A report whose parts fit in a few sentences carries no headings".
  - **Class:** short reports.
  - **Inputs:** (1) a dead link. (2) A one-command crash with pasted output.
- §11 preamble, "An item applies only where the rule it asks about applies, … skipped, not answered with 'none'", "An item that applies is answered by pointing at a sentence …, or by naming the finding", and "they go in the review or the hand-over note".
  - **Class:** checklist items whose condition the draft does not meet.
  - **Inputs:** (1) a docs typo reviewed against Ownership. (2) A colleague message reviewed against Count.
- request-genre, the opening sentence and the slot intro sentences "Every request carries the first two" and "Each other slot appears only where its condition holds".
  - **Class:** requests whose conditional slots do not hold.
  - **Inputs:** (1) a two-paragraph request for a CLI flag. (2) A request for a changed default.
- request-genre, the boundaries of the "Who else is blocked", "What is out of scope", and "Alternatives" headings, and the "Grounding, for a request" sentence.
  - **Inputs:** (1) a request for a new dependency, where "Who else is blocked" fires. (2) A doc clarification request, where it stays quiet.
- colleague-message, the Failing output row ("Where a run link holds the rest, …").
  - **Class:** a chat paste backed by a CI link.
  - **Inputs:** (1) "main is red" with a GitHub Actions link. (2) A failed staging deploy with an Argo log link.
- worked-cases, the intro and case 7. A worked case is an example, and its class is the short report that is only its core.

Each of these sentences restates a rule the skill already has. Under rule 9 that makes it a patch (rule 7):

- request-genre slot intro: "and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." It restates the negative-result rule of the Alternatives slot in the same list and of §3, and the each-section-adds-a-fact rule of §7 and §9.
- request-genre Alternatives: "and it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." It restates §3 and has already drifted from it. §3 says "under a heading or in a sentence", and worked case 3 uses a heading.
- request-genre prior proposals: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." It restates §4's null-search rule. It also leaves §4's "a slot the … genre has for what you searched" with no slot to point at in this genre.
- §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." It restates the new slot intro of request-genre. Its threshold, "a few paragraphs", differs from the "a few sentences" a few lines earlier.
- §8: "the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)". It cites §6 and then restates §6's new condition in other words. "what the expectation rests on, where the core does not show it (§5, question 4)" does the same to question 4.
- §11 preamble: "and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." It restates the preamble's own "they go in the review or the hand-over note". It also restates project-conventions: "ownership, duplicates, and disclosure need no line in it."
- §11 items: the added conditions "where a reader could know another way…" (Goal), "where more than one project could own the defect" (Ownership), "where the search found something" (Duplicates), "where there are several reports or a related one is known" (Count), "where the core does not show the expectation" (Grounding), "where a reader could take one kind of evidence for another" (Attribution), and "where anything was changed" (Redaction). The new preamble already makes every item inherit its rule's condition, so each of these restates that condition. Grounding has already drifted: "core" against question 4's "observation shows the expectation by itself".
- colleague-message Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". It restates the new boundary of §3 more narrowly.
- request-genre and project-conventions: "the acceptance criterion is the one a backlog item most often lacks" and "the acceptance criterion, the slot a backlog item most often lacks". These are one statement kept in two files and edited together.

Two more things fall outside rule 9's test. First, a misspelled name in a document is the example in §3, §4, §5 question 4, §6 Version, §8, and worked case 7. Rule 2 asks for examples from unrelated domains. Second, the §8 sentence also reaches the question genre, whose reference file was not provided, so I could not check it against those slots.

Verdict: contains patches
