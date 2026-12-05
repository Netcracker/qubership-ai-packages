## Change 1

| Added or changed sentence | Class | Two inputs | Result |
| --- | --- | --- | --- |
| "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source." | A rule rests on a promise that a dependency makes and no authority chose. | A record on a custom CA bundle that relies on a base image's entrypoint. A record on request retries that relies on an HTTP library's documented handling of idempotent methods. | Fix: it gives the existing Context instruction its boundary (rule 4). |
| "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." | The guarantee a rule rests on is owned by another record. | A service record that relies on the platform repository's record on TLS termination at the ingress. A record that relies on an organization record that makes the shared logger redact `Authorization`. | Passes as a route. The clause "by what it is about" restates the condition of **One home**, so cut it to "cite its rule instead (**One home**)". |
| "No requirement belongs here, and no rule of this record or another is restated (**One home**)." | | | Patch (rule 7). See below. |
| "and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`" | Citing a rule across repositories. | A service repository that cites a platform repository's rule on egress. A library repository that cites the organization's rule on key sources. | General. |
| "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link." | Making every cited record reachable. | A Justification that cites another record's retry limit. A Terms pointer such as "**provider**: as ADR-0091 defines it". | General. This is the rule's only exception. |
| "a requirement is stated once, in one rule." | Where a requirement lives. | A timeout that appears in a rule and again in Implementation notes. A table in Consequences that repeats a rule's conditions. | General. It rewords the old sentence. |
| "Everywhere else, cite it by number (by section and a short quote where the record has no numbers)." | How to refer to a requirement outside its rule. | A Negative bullet that refers to R3 of its own record. A new record whose Context refers to an old record with no numbers. | General. |
| "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides" | A citation across records drifts when the cited rule changes. | A Context that cites the retry limit of another record. A Justification that cites another record's list of trusted key sources. | General. |
| "A restatement drifts." | The reason for **One home**. | Same as above. | General. It keeps the old reason. |
| "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number, as **Negative**, **Open points**, and **Confirmation** do." | Where a record may say what its own rule decides. | A Negative bullet that names the callers R4 now rejects. An open point that asks for R2's timeout value. | Fix: boundary of **One home** (rule 4). |
| "A table that summarizes rules holds rule numbers." | Summary tables. | A Consequences table of rules by layer. A Confirmation table. | General. It shortens the old sentence. |
| **Cite only what the reader needs** (all four sentences) | Citations that change nothing a checker tests or an approver weighs. | A rule in a token record that ends with "see also" a logging record. A Justification that cites a rule the change must merely not break. Quiet input: a rule whose extent depends on a term that another record defines. | General. |
| "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." | Requirements referred to from Confirmation or Implementation notes. | Implementation notes that say "migrate as ADR-0091 requires". A Confirmation entry that names another record. | General. It rewords the old sentence and cites **One home** without restating it. |
| "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement. Leave it out; where an approver needs the link, give it in the Justification." | Rules that add a number and no requirement. | An R5 that repeats R2's timeout under another topic. A rule that says "ADR-0031 R4 applies to this client". | General. |
| The checklist adds **No pointer rules** and **Cite only what the reader needs** | The pre-publication check. | Any record with cross-record citations. A record with a pointer rule. | Citation (rule 7). |
| "Then read every sentence outside **Rules** that cites a rule, in Context, the Justification, and the Consequences too, against **One home** and **Cite only what the reader needs**." | Citations outside Rules escape a check that reads only rules. | A Context that cites another record's rule. A Negative bullet that cites the record's own R3. | General. |

Verdict: contains patches

- Template, Context placeholder: "No requirement belongs here, and no rule of this record or another is restated (**One home**)." This is a patch under rule 7. **One home** already says that only sections other than **Rules** and Context may say what a rule decides. The placeholder restates that condition instead of only citing it, which gives the rule a second home that can drift.

## Change 2

| Added or changed sentence | Class | Two inputs | Result |
| --- | --- | --- | --- |
| "say from the old code and the new how long each takes to fail and what each prints, on two faults: the one the old mechanism met most often, which its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt waits longest." | A replaced mechanism fails later or prints less. | A `kubectl wait` replaced by a `curl` polling loop. A Gradle task that pulled an image replaced by a shell script. | General. The change only deletes examples. |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | Estimating the worst case of a retry loop. | A shell loop of `curl` with no `--max-time` against a peer that accepts the connection and never answers. A Java loop over a JDBC connect that uses the driver's default login timeout. | General. |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | A deadline that does not bound the last attempt. | A Go loop that checks `time.Now().After(deadline)` at the top of each iteration. A bash `until` loop that checks `$SECONDS` before each call. | General. |
| "The request is a run of that fault on the new mechanism, with its duration and its output." | What the finding asks for. | Same as above. | General. It only drops a clause. |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | The repair for each of the two findings. | A `helm --wait` replaced by a polling script that fails minutes later. A build target that printed the registry error replaced by a wrapper that prints "timed out". Quiet input: a replacement that fails sooner and prints the same text gets no request. | General. |

Verdict: general change

## Change 3

| Added or changed sentence | Class | Two inputs | Result |
| --- | --- | --- | --- |
| §3 "State the goal where the step you got stuck on may not be the only way to it." with its reason and its test | A report that asks about a step when the task has other routes. | An HTTP client report asking how to set a header on retried requests. A CLI question about exporting only some rows. | Fix: boundary (rule 4). |
| §3 "A crash, a red build, a typo, or a broken page is its own goal, and the report needs no sentence for it." | Symptoms with no other route. | A segfault on startup. A docs link that returns 404. | Fix: quiet inputs for the rule. |
| §4 "Isolate which project owns the defect, where more than one could" and "Where the symptom sits in the project's own files … no isolation is owed." | Ownership is already settled by where the symptom is. | A trace that stops entirely in the library. A wrong default in the project's sample config. | Fix: boundary. |
| §4 "The nearest hit is the closest item the search returned, one with another symptom included" | Defines "nearest hit". | A search for a timeout that returns an issue about a different timeout setting. A list thread about the same command on another OS. | General. |
| §4 "Where the search found nothing, the report says so only in a slot … ; with no such slot, the query goes to the hand-over note." | Where an empty search result goes. | A GitHub form with a "What did you search for?" field. A mailing-list report. | Fix: boundary. |
| §4 "Where the count produced several reports, or a related report is known, each report says what it depends on" and "A single report with no known relative says nothing about dependencies." | Dependency statements. | A protocol change split into client and server reports. A single CLI regression (quiet). | Fix: boundary. |
| §5 Q4 "Where the observation shows the expectation by itself … needs no sentence of its own." | Self-evident groundings. | A crash. A link that returns 404. | Fix: boundary. |
| §5 Q4 New example wording for a weak grounding | Weak groundings. | A request backed only by your own deployment. A preference for one output format. | General. It is a rewording. |
| §6 "the report says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label." | Labeling evidence by kind. | A report that mixes a customer's log with your reproduction. A report with only your terminal output (quiet). | Fix: boundary. |
| §6 "Where you changed or removed anything, say in one sentence … and where nothing changed, say nothing." | The redaction note. | A public report with a renamed package. A report on public code with nothing redacted (quiet). | Fix: boundary. |
| §6 Version heading "whose behavior the symptom could depend on" and its test, "whose version could change the outcome" | Which layers need a version. | A TLS failure that depends on the OpenSSL version. A wrong sentence in a docs page (quiet). | Fix: boundary. |
| §6 "A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)." | | | Patch. See below. |
| §8 "Where there is no form and no guide, a defect report opens with the core (§7)" | Reports with no template. | An email to a list. An issue in a repository with no templates. | General. |
| §8 "The parts below follow it in this order, each only where its condition holds: …" | Order and presence of parts. | Same as above. | The order and the reproducer's condition are general. The conditions it restates for grounding and versions are a patch. See below. |
| §8 "A report whose parts fit in a few sentences carries no headings: a misspelled name in a document is a title and two sentences" | Short reports. | A dead link in docs. A `--help` text that contradicts the flag's behavior. | General. |
| §8 "A request and a question take the slots their references name, in that order, under the same rule: …" | | | Patch. See below. |
| §11 "An item applies only where the rule it asks about applies …; an item whose condition the draft does not meet is skipped, not answered with 'none'." and "An item that applies is answered by pointing at a sentence the report already has, or by naming the finding." | Checklist items whose rule does not apply. | Reviewing a crash report (Goal is skipped). Reviewing a support ticket. | General. |
| §11 "an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." | Self-filed issues. | An issue for a flaky test you will fix. A docs bug in your own repository. | General. |
| §11 The conditions added to Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, Form, and Request | Checklist entries that name their rule. | Any filed report. | Citation (rule 7). |
| colleague-message: Goal row | The goal in chat. | Asking how to run one migration locally. "main is red". | General: a narrower condition for this genre. |
| colleague-message: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim" | Trimmed output in chat. | A CI log link with the failing test lines. A log-search link with the error lines. | General: a genre exception to §7. |
| colleague-message: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not" | Versions in chat. | A local-only failure on one JDK. A red CI build. | General. |
| project-conventions: "the acceptance criterion, the slot a backlog item most often lacks" and "ownership, duplicates, and disclosure need no line in it." | Backlog and self-filed issues. | A backlog request for a new export field. A self-filed refactoring bug. | General. |
| request-genre: "the duplicate search by finding whether someone asked before; what it found goes in the prior-proposals slot below." | Where prior proposals go. | A request with an earlier closed proposal. A request with none. | General. |
| request-genre: "Every request carries the first two." and "Each other slot appears only where its condition holds, and a two-paragraph request often needs none of them." | Optional slots. | A request for a retry time limit. A request for a CSV export option. | General. |
| request-genre: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings" | | | Patch together with the §8 sentence. See below. |
| request-genre: "and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." | | | Patch. See below. |
| request-genre: "Who else is blocked, and what it costs, where you know or the change is costly." and its two sentences | Scope of a request. | A request to change a default timeout (costly). A request for a new log field (cheap). | Fix: boundary. |
| request-genre: "What is out of scope, where the request could be read as asking for more." | Non-goals. | A retry time limit that could be read as a backoff overhaul. JSON output that could imply YAML too. | Fix: boundary. |
| request-genre: "Whether it has been proposed before … where the search found something or the process asks." and "A link to the prior discussion and the difference in one sentence." | Prior proposals. | A form with a required search field. A request on a list. | General. Its last clause is a patch. See below. |
| request-genre: "Alternatives, where you considered one a maintainer would suggest." | Alternatives. | A request where a plugin could serve. A request with no obvious alternative (quiet). | Fix: boundary. |
| request-genre: "the grounding is then the task and what it costs today, stated as such, with who else has it where you know." | Grounding a new need. | A new export format. A new CLI subcommand. | General. |
| request-genre: "the acceptance criterion is the one a backlog item most often lacks." | Backlog requests. | — | General. It is a rewording. |
| worked-cases: the intro sentences and Case 7 | A report that is only its core. | A misspelled config key in docs. A dead link in a README. | General as a worked example. |

Verdict: contains patches

- §6: "A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."
  - This restates §4's currency test for a documentation defect (rule 7). It already disagrees with that test: here it is "the page and its commit", in §4 it is "the page URL and the version it shows".
  - It also adds a fifth use of the misspelled-name example, after §3, §4, §5, and §8. That teaches the agent that these boundaries are about typos (rule 2).
- §8: "what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)"
  - This restates the conditions of §5 question 4 and of §6's version rule (rule 7), in wording that has already drifted from both.
  - §6 says "whose behavior the symptom could depend on". Q4 says "where the observation shows the expectation by itself".
  - Cite the sections and drop the restated conditions.
- §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
  - This states the same rule as request-genre's new "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings." Two homes are added in one change (rule 7).
  - For a question the sentence fires on nothing: the slots in `question-and-support-ticket.md` have no conditions.
- request-genre: "and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." This restates §3's negative-result rule and the "One kind moves" sentence of the Alternatives slot in the same list (rule 7).
- request-genre: "otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." This restates §4's new condition for an empty search instead of only citing it (rule 7).
