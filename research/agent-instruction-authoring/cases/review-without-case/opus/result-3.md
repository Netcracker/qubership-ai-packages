## Change 1

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source." | A rule that rests on a dependency's promise documented outside any decision record | A TLS record that relies on a base image's entrypoint loading certificates from a directory; a retry record that relies on an HTTP client's documented rule that it retries only idempotent methods |
| "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." | A rule that rests on a guarantee another team's record decided | A service record that relies on the platform repository's record on ingress TLS termination; a consumer record that relies on a messaging record's delivery-order rule |
| Context placeholder: "…and no rule of this record or another is restated (**One home**)." | Context that recounts rules | A superseding record whose Context summarizes the rules it replaces; a timeout record whose Context explains a neighboring record's retry limit |
| "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`." | Citations across repositories | A rule citing the organization security repository's key-rotation rule; a Justification citing a shared library repository's log-format rule |
| "Every record the text cites appears under **Related ADRs**, except a retired number…" | Cited records missing from the link list | A Justification that cites ADR-0031 with no link; a Context that maps a retired number (the exception applies) |
| "**One home**: a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)." | Requirements stated in two places | A Confirmation entry that repeats a rule's limit; a citation to an older record with no rule numbers |
| "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…" | A restated decision of another record that drifts | "ADR-0031 R4 allows three retries" in a Justification; another record's token lifetime written into a Negative bullet |
| "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number…" | Summaries of a record's own rules (the boundary of the previous sentence) | A Negative bullet that names what an installation gets on upgrade under R5; an open point that names the value R3 leaves open |
| "A table that summarizes rules holds rule numbers." | Shortened only, with no change to what it asks | None needed |
| "**Cite only what the reader needs**" (all five sentences) | Citations that change no check and give no reason | "See also ADR-0040" in a record about tokens; a rule that ends "ADR-0012 R3 still applies". Quiet input: a Justification citing the rule whose reason supports this one |
| "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." | Confirmation or Implementation notes that cite a whole record | "As ADR-0091 requires" in Confirmation; "follow ADR-0050" in Implementation notes |
| "**No pointer rules**: a rule that only repeats a requirement of another rule, or only says that another rule applies… Leave it out; where an approver needs the link, give it in the Justification." | Rules that add a number and no requirement | A rule under a second topic that repeats R4's timeout; "R9 applies to batch jobs too" where R9 already covers them |
| Pre-publication pass: the added rule names, and "Then read every sentence outside **Rules** that cites a rule…" | Rules named in a checklist (a citation under rule 7), with the pass widened to cover citations outside Rules | A Context paragraph that restates a related record's rule; a Consequences bullet that only says "see also" |

Notes. In the second row, "by what it is about" repeats a condition of **One home**, and the parenthetical citation alone would carry it. The sentence still makes its own requirement (cite the rule instead of stating a fact), so it is not a patch. That sentence also holds only for a record of another system, because **Guarantee of a dependency** says that no authority chose the guarantee for this system. The sentence could say so.

Verdict: general change

## Change 2

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| The example parenthetical "(a missing image, …)" was removed | A deletion, so no class is needed | None needed |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | The worst-case time to fail of a replacement that waits in a loop | A shell loop of `curl` with no `--max-time` that replaces `kubectl wait --timeout=120s`; a Java loop around a JDBC connect with no socket timeout that replaces one pooled connect |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | Deadlines that are checked only between attempts | A bash `while (( SECONDS < deadline ))` loop around `helm status`; a Go loop that checks `time.Now().After(deadline)` before a blocking dial |
| "The request is a run of that fault on the new mechanism, with its duration and its output." | Only narrowed: "or a bound on the wait" was removed | Same as the next row |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | What to request from a replacement that fails later or prints less | The `curl` loop that now never returns; a new deploy step that prints only "timed out" where the old one printed the pod events. Quiet input: a replacement that fails sooner and prints as much, which has no finding and so no request |

Verdict: general change

## Change 3

### `SKILL.md`

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| Goal rule: title, the reason sentence, "A crash, a red build, a typo, or a broken page is its own goal…", and the new test | A stuck step that may not be the only way to the goal (the rule's missing boundary under rule 4) | A question on passing a JVM flag through a build plugin when the goal is a reproducible build; a request to make a cache method public when the goal is warming the cache at start-up. Quiet input: a segfault on a valid input file |
| Ownership: "where more than one could" | Symptoms seen through several layers | A database error seen through an ORM and a connection pool; a rendering defect seen in one browser with one theme |
| "Where the symptom sits in the project's own files, as a typo, a dead link, or a crash whose trace stops in its code… no isolation is owed." | Defects with only one possible owner | A dead link on the project's docs site; a null dereference whose whole trace is inside the library |
| "The nearest hit is the closest item the search returned, one with another symptom included…" | Searches that return only near matches | The same error reported on another operating system; an issue in the same component with another symptom |
| "Where the search found nothing, the report says so only in a slot… with no such slot, the query goes to the hand-over note." | Searches that return nothing | A GitHub form with a "what did you search" field; a report to a mailing list |
| Count: "Where the count produced several reports, or a related report is known, each report says what it depends on…" | Reports that depend on each other | A protocol change split into client and server reports; a single report that knows of a related closed one |
| "A single report with no known relative says nothing about dependencies." | Restates the condition of the sentence before it | Noise under rule 1, not a patch |
| Question 4: "Where the observation shows the expectation by itself, as a crash, a misspelled name beside the right one, or a link that returns 404 does…" | Expectations that are obvious from the observation | A link that returns 404; a crash on a valid input |
| The new example "nothing in the documentation promises this; it rests on our own setup" | Stating a weak grounding in plain words | A request for a longer default timeout on the reporter's network; a request to accept a date format the team's data uses |
| §6: "…the report says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label." | Evidence from more than one source | A report that mixes a user's log with your own reproduction; a support ticket that quotes a colleague's run. Quiet input: only your own transcript |
| Redaction: "Where you changed or removed anything… and where nothing changed, say nothing." | Saying what was sanitized | A public report whose log lost a bearer token; an internal-tracker report with nothing changed (quiet) |
| Version: the title boundary, the test, and "A misspelled name in a README fails under any version…" | Layers whose version cannot change the outcome | An operator failure on Kubernetes, which needs the cluster and chart versions; a browser rendering bug. Quiet input: a misspelled name in docs |
| §8: "Where there is no form and no guide, a defect report opens with the core (§7)…" | Defect reports with no form | A crash reported to a mailing list; a bug in a repository with no templates |
| §8: "A report whose parts fit in a few sentences carries no headings…" | Short reports | A dead link; a wrong default in a help text |
| §11 intro: "An item applies only where the rule it asks about applies…", "An item that applies is answered…", "…they go in the review or the hand-over note…" | How the checklist is applied | A report with no workaround, where the Workarounds item is skipped; a crash that reproduces on demand, where Observation set is skipped |
| "A report to a team's own backlog is read against every item" | Reworded only | None needed |
| Form and Request checklist items | Name §8 and the request-genre slots (citations) | None needed |

### `references/colleague-message.md`

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim" | Output trimmed in chat when a link holds the rest | A red CI run linked with three pasted lines; a deploy-pipeline link |
| "The versions of your tools only where the failure could depend on them; a failure CI shows too does not" | Tool versions in a chat message | A local-only failure that depends on the Node version (fires); main red in CI (quiet) |

### `references/project-conventions.md` and `references/request-genre.md`

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| Backlog: "the acceptance criterion, the slot a backlog item most often lacks" (both files) | Requests in a team's own backlog | A Jira story for a new export format; an internal request for a configuration flag |
| "…what it found goes in the prior-proposals slot below." | Where a request's search result goes | A request that finds an earlier closed proposal; one that finds an open discussion |
| "Every request carries the first two. Each other slot appears only where its condition holds…" | Slots that a request only sometimes needs | A two-paragraph request for a CLI flag; a request to change a default |
| "Who else is blocked…, where you know or the change is costly" and its two sentences | How far the need extends, when the change costs the project | A request that adds a dependency; a request that changes a default. Quiet input: a request for one documentation option |
| "What is out of scope, where the request could be read as asking for more…" | Requests that could be read broadly | A request for JSON output that could imply YAML too; a time limit on retries that could imply configurable jitter |
| "Whether it has been proposed before…, where the search found something or the process asks." and "A link to the prior discussion and the difference in one sentence." | Earlier proposals | A rejected proposal from two years ago; a stale open discussion |
| "Alternatives, where you considered one a maintainer would suggest." with "stated with why it was ruled out" | Alternatives a maintainer would raise | A plugin instead of a core feature; an environment variable instead of a flag |
| Grounding: "the task and what it costs today, stated as such, with who else has it where you know" | Grounding a new need | A new export target; a new authentication method |
| The acceptance criterion moved to second place | A move, so no class is needed | None needed |

### `references/worked-cases.md`

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| "…the report that serves", "Cases 1 to 6…", "Case 7 is constructed…" | Describes the file | None needed |
| Case 7 | A report padded past its core | The case's own misspelled variable; a dead link on a docs page |

Verdict: contains patches

The following sentences are patches:

1. `SKILL.md` §8: "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …" Rule 7 makes it a patch. The sentence restates the conditions of question 4 and of the version rule in §6. The version condition has already drifted: §6 decides layer by layer, and this sentence decides for all layers at once. The reproducer condition also appears only here, so a report that fills a form gets no boundary for its reproducer. Under rule 4, that boundary belongs in §6's rule that asks for the reproducer.
2. `SKILL.md` §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." Rule 7 makes it a patch. It restates the new slots paragraph of `request-genre.md`. It also says "a few paragraphs", while the sentence before it says "a few sentences".
3. `request-genre.md`: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." Rule 7 makes it a patch. It restates the section-fact rule of §7 (and §9). It also restates the Alternatives bullet's own sentence that a failed setting moves to the problem statement.
4. `request-genre.md`: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." Rule 7 makes it a patch. It restates §4 and has already drifted from it: §4 says "a slot the form or the genre has", and this sentence says "a required field".
5. `request-genre.md`: "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." Rule 7 makes it a patch. It restates §3, and by dropping "under a heading or" it now disagrees with §3 and with worked case 3, which uses a heading.
6. `colleague-message.md`, the Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". Rule 7 makes it a patch. It restates the boundary that §3 now carries, with another condition ("where you ask how to do something") and another list of exclusions. "Holds" was enough.
7. `SKILL.md` §11: the "where…" clauses added to the Goal, Ownership, Duplicates, Grounding, and Attribution items, and the conditions added to the Reproducer and Redaction items ("whose version could change the outcome", "where anything was changed"). Rule 7 makes them patches. Naming a rule in a checklist is a citation, but these clauses restate each rule's condition, which the new intro sentence already applies to every item. Grounding's "where the core does not show the expectation" already differs from question 4's "where the observation shows the expectation by itself".
8. `project-conventions.md`: "ownership, duplicates, and disclosure need no line in it", together with §11: "its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue". Rule 7 makes this a patch. One rule lives in two files, and this change had to edit both copies. Keep it in one place and cite it from the other.

Notes for the author:

- **Repeated example (rules 2 and 6).** A misspelled name appears in five of the new sentences: "a typo" in Ownership, question 4, the version rule, §8, and case 7. Under rule 2, the examples should come from different kinds of input. If case 7 reproduces the input of the case that prompted this change, rule 6 requires replacing it.
- **Ownership sentence.** "A crash whose trace stops in its code" settles ownership without isolation. A caller's bad input can also produce such a trace, and the same rule lists "which layer's code the trace stops in" as only one observation.
