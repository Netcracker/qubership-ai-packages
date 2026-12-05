## Change 1: `adr-authoring`

| Added or changed sentence | Class | Two inputs | Finding |
| --- | --- | --- | --- |
| Guarantee: "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** …" | A record that relies on a promise documented outside any decision record | A TLS record that relies on a base image's documented CA-loading entrypoint; a retry record that relies on an HTTP library's documented idempotency of `PUT` | Fix: it gives the rule its missing boundary (rule 4) |
| Guarantee: "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." | A guarantee that another record's rule provides | A caching record that relies on the auth record's token-lifetime rule; a deployment record that relies on a logging record's stdout rule | Has a class and two inputs. The clause "by what it is about" restates the condition of **One home** |
| Template, Context: "No requirement belongs here, and no rule of this record or another is restated (**One home**)." | Context that repeats a rule | A Context that summarizes another record's retry limit; a Context that repeats this record's R2 | **One home** already excludes Context ("a section other than **Rules** and Context may say what the rule decides"). This restates that rule |
| Numbers freeze: "… and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`." | Citing a rule across repositories | A service record that cites the platform repository's ingress record; a library record that cites a security team's key-rotation record | General |
| Numbers freeze: "Every record the text cites appears under **Related ADRs**, except a retired number …" | Records that are cited but not linked | A Justification that cites ADR-0031 without listing it; a Context that maps a retired number to its replacement | General. The exception has a reason |
| One home: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)." | Restated requirements | A Confirmation entry that repeats R3's condition; a Negative that quotes an unnumbered legacy record | General |
| One home: "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides …" | A cross-record citation that drifts | A Justification that says "ADR-0031 R4 allows three retries"; a Consequence that states another record's key-rotation period | General |
| One home: "In the rule's own record, a section other than **Rules** and Context may say what the rule decides …" | Where a record may restate its own rule | A Negative that names the case R4 now rejects; an Open point about R2's timeout | Fix: boundary |
| One home: "A restatement drifts." / "A table that summarizes rules holds rule numbers." | Reworded, with the same ask | None needed | None |
| Cite only what the reader needs (whole bullet) | Citations that change no check and no reason | A Context line "see also ADR-0012"; a rule ending "(subject to ADR-0040 R2)" that only reminds. Quiet input: a rule whose extent comes from another record's term | General. Its boundary is in its first sentence |
| Every requirement is a rule: "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." | A reference that points at a record and not at its rule | Implementation notes that say "as ADR-0091 requires"; a Confirmation entry that names only the record | General |
| No pointer rules: "… only repeats a requirement of another rule …; Leave it out; where an approver needs the link, give it in the Justification." | Rules that add a number and no requirement | R7 repeats R3's timeout; R9 says "ADR-0050 R1 applies to this service" | General |
| Drafting: the added rule names, and "Then read every sentence outside **Rules** that cites a rule …" | Citations outside Rules | A Justification that cites another record; a Consequence that cites this record's R4 | Names rules, which counts as a citation under rule 7. General |

Patches:

- "No requirement belongs here, and no rule of this record or another is restated (**One home**)." Rule 9 by way of rule 7: it restates a rule the instruction already has. The template placeholder can keep "No requirement belongs here" and add a bare pointer to **One home**.
- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." Rule 9 by way of rule 7: "by what it is about" restates the condition of **One home**. "Cite its rule instead (**One home**)" carries the same boundary.

Verdict: contains patches

## Change 2: `final-review`

| Added or changed sentence | Class | Two inputs | Finding |
| --- | --- | --- | --- |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | How long a replacement loop takes to fail | A shell loop of `kubectl get` that replaces `kubectl rollout status`; a client retry loop that replaces one HTTP call | Restates `test-authoring` §3, *A change that replaces a mechanism owes a run of its failures*, word for word |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | Same | Same | Restates the same paragraph of `test-authoring` §3 |
| "The request is a run of that fault on the new mechanism, with its duration and its output." | The request for a replaced mechanism | Same | Edited by deleting "or a bound on the wait". It is a general change and a deletion |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | The remedy for a replacement that fails later or prints less | Same | Restates "Where the new one fails later than the old, it gets a deadline …; where it prints less, it prints what the old one printed" from `test-authoring` §3 |

The deleted examples "(a missing image, a peer that does not answer, a wrong credential)" need no class.

Patches:

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."

All three are patches under rule 9 by way of rule 7: they restate `test-authoring` §3, which `final-review` loads. They also break the skill's own opening instruction to cite the other skills' sections and "do not restate them here". The fix is to cite that §3 paragraph from item 3.

Verdict: contains patches

## Change 3: `problem-report-authoring`

| Added or changed sentence | Class | Two inputs | Finding |
| --- | --- | --- | --- |
| §3 "State the goal where the step … may not be the only way to it." The sentences "A maintainer who knows another way …" and "A crash, a red build, a typo, or a broken page is its own goal …", and the conditioned *Test* | Reports where the stuck step hides a task with other routes | A question about setting a header through a client's interceptor (fires); a parser crash (quiet) | Fix: boundary |
| §4 "Isolate … where more than one could" and "Where the symptom sits in the project's own files … no isolation is owed." | Isolation where only one owner is possible | A failure of an operator deployed through Helm (fires); a dead link in a docs page (quiet) | Fix: boundary |
| §4 "The nearest hit is the closest item the search returned, one with another symptom included …" | The meaning of "nearest hit" | A tracker search that returns a different crash in the same parser; a list-archive thread on a similar timeout | General |
| §4 "Where the search found nothing, the report says so only in a slot … with no such slot, the query goes to the hand-over note." | Empty search results | A GitHub form with a "what did you search" field; a mailing-list report with no such slot | Fix: boundary |
| §4 "Where the count produced several reports, or a related report is known, each report says what it depends on …" and "A single report with no known relative says nothing about dependencies." | Dependency statements | A protocol change split into client and server reports (fires); one standalone CLI bug (quiet) | Fix: boundary |
| §5 Q4 "Where the observation shows the expectation by itself, as a crash, a misspelled name …, or a link that returns 404 does, the observation is the grounding …" | Expectations that the observation already shows | A segfault in a compression library; a 404 from a docs link | Fix: boundary |
| §5 Q4, new example "nothing in the documentation promises this; it rests on our own setup" | Wording a weak grounding | A request based on one deployment's proxy; a preference for a log format | Reworded example. General |
| §6 "… wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label." | Labeling the source of evidence | A report that mixes a reporter's log with your own run (fires); a report with only your own transcript (quiet) | Fix: boundary |
| §6 "Where you changed or removed anything … and where nothing changed, say nothing." | The redaction notice | A vendor ticket with a host name substituted (fires); a public library report with nothing private (quiet) | Fix: boundary |
| §6 "… every layer … whose behavior the symptom could depend on." The sentence "A misspelled name in a README fails under any version …", and the changed *Test* | Versions of layers that cannot change the outcome | A JDBC timezone bug across JVM versions (fires); a typo in a README (quiet) | Fix: boundary |
| §8 "Where there is no form and no guide, a defect report opens with the core …" and the conditional parts that follow | Reports with no form | A short dead-link report; a crash in a build plugin that needs a reproducer | General overall. Two of the clauses restate conditions held elsewhere (see the patches below) |
| §8 "A report whose parts fit in a few sentences carries no headings …" | Short reports | A typo in an error message; a broken anchor in a docs page | General |
| §8 "A request and a question take the slots …, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." | Headings and slots for requests and questions | A request for a timeout option; a question about retry semantics | `request-genre.md` states the same rule (see the patches below) |
| §11 intro: "An item applies only where the rule it asks about applies …; skipped, not answered with 'none'" and "An item that applies is answered by pointing at a sentence … or by naming the finding." | Applying the checklist | Review of a vendor ticket; review of a short typo report | Fix: boundary |
| §11: "… its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." | Issues you file to fix yourself | Your own repository's flaky test; your own repository's broken config default | `project-conventions.md` states the same rule (see the patches below) |
| §11 items: Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, Form, and Request | Checklist naming of rules | — | Citations under rule 7. General |
| `colleague-message.md` Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none" | — | — | Restates the §3 boundary |
| `colleague-message.md` Failing-output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim" | Chat messages that a run link backs | A red CI job shared in chat; a failed deploy-pipeline log | General. It adapts §7 for this genre |
| `colleague-message.md` Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not" | — | A local-only build failure; a failure that CI also shows | The first clause restates the §6 condition. The second clause is general |
| `project-conventions.md`: "… for a request, the acceptance criterion, the slot a backlog item most often lacks." | Backlog requests | A Jira story for an export option; a GitLab issue for a dashboard filter | General. `request-genre.md` states the same claim, and the change edited both copies |
| `project-conventions.md`: "ownership, duplicates, and disclosure need no line in it." | — | — | Duplicates the §11 sentence |
| `request-genre.md` intro: "… what it found goes in the prior-proposals slot below." | — | — | Reworded. General |
| `request-genre.md`: "Every request carries the first two." and "Each other slot appears only where its condition holds …" | Optional slots of a request | A two-paragraph request for a flag; a request for a new dependency | The first sentence is general. The second duplicates the §8 sentence |
| `request-genre.md`: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." | — | — | Restates §8 and the §3 negative-result rule, which the same file's Alternatives bullet already cites |
| `request-genre.md` "Who else is blocked … where you know or the change is costly." The bullet's sentences | Reach of a request | A request that adds a dependency to a CLI (fires); a request for a docs example (quiet) | Fix: boundary |
| `request-genre.md` "What is out of scope, where the request could be read as asking for more." | Non-goals | A request for streaming reads that a reader could take to include writes (fires); a request for one missing flag (quiet) | Fix: boundary |
| `request-genre.md` prior proposals: "A link to the prior discussion and the difference in one sentence." | Prior proposals | A request that repeats a closed proposal for a config key; a request that differs from an open RFC | General |
| `request-genre.md` prior proposals: "… otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." | — | — | Restates the condition from §4 |
| `request-genre.md` Alternatives: "… where you considered one a maintainer would suggest." The edited bullet | Alternatives | A request where a plugin is the obvious alternative (fires); a request with no plausible alternative (quiet) | Fix: boundary |
| `request-genre.md` grounding: "… the task and what it costs today, stated as such, with who else has it where you know." | New needs with no documented promise | A request for a capability nobody else has asked for; a request that several users share | General |
| `worked-cases.md` intro and Case 7 | Reports that are only their core | A misspelled environment variable on a docs page; a wrong default in a config table | General as an example. See the note on rule 2 below |

Patches:

- `colleague-message.md`: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". Rule 9 by way of rule 7: it restates the boundary §3 now carries. "Holds" was enough.
- `colleague-message.md`: "The versions of your tools only where the failure could depend on them". Rule 9 by way of rule 7: it restates the §6 condition.
- §8: "the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)". Rule 9 by way of rule 7: it restates §6's condition in different words, so the two copies already read differently.
- §8: "what the expectation rests on, where the core does not show it (§5, question 4)". Rule 9 by way of rule 7: it restates Q4's new boundary ("where the observation shows the expectation by itself") in different words.
- §8: "a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings". `request-genre.md` also says "Each other slot appears only where its condition holds" and "a request that fits in a few paragraphs carries no headings". Rule 9 by way of rule 7: one rule is stated in two files. Keep one copy and cite it from the other.
- `request-genre.md`: "… and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." Rule 9 by way of rule 7: it restates the negative-result rule of §3, which the Alternatives bullet in the same file already cites.
- `request-genre.md`: "otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says". Rule 9 by way of rule 7: it restates §4's condition next to the citation.
- `project-conventions.md`: "ownership, duplicates, and disclosure need no line in it." Also §11: "… go in the hand-over note where they name anything, not in the issue." Rule 9 by way of rule 7: the same rule is in two files, and the change edited both copies.

Rule 2 issue, which is not itself a patch: the new examples keep coming back to one input. They are a misspelled name or typo in a document in §4, §5 Q4, §6, §8, and Case 7. Draw the quiet-case examples from different domains, such as a dead link, a crash in the project's own code, or a wrong default in a table.

Verdict: contains patches

## Change 4: `test-authoring`

| Added or changed sentence | Class | Two inputs | Finding |
| --- | --- | --- | --- |
| §1: "A regression test is observed failing on the code before the fix and passing after it." | Evidence that a regression test can fail | A Go test for an off-by-one in a parser; a pytest test for a timezone bug | The requirement that the pull request carries the evidence is removed. General |
| §1: "Check that the failure on the base commit names the bug's symptom, not a missing symbol." | — | — | Moved, unchanged. Needs no class |
| §1: "A test nobody has seen red is a claim." | Unverified regression tests | A JUnit test added with a fix; a Jest test added after the fix | General. It rewords the old sentence |
| §1: "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line." | The boundary between this skill and the change-description skill | A fix in a squash-merge repository; a test-first commit under rebase and merge | General. It agrees with `change-description-authoring` §2, *Verification*, which leaves out "fails without the change" |
| §5 row: "No failing run on the base commit, by the author or by a test-first commit" | Regression tests never seen red | Same as the §1 inputs | General. The column header is "How it shows in the diff", and a run by the author does not show there |
| §11: the clause "and does the pull request show it" is deleted | — | — | A deletion. Needs no class |

There are no patches. The edit leaves a contradiction that rule 7 asks to reconcile in the same edit. The §3 table row "A bug fix in a private helper" still says "the red run on the base commit is in the pull request", which contradicts the new §1 deferral. Also, the §5 cell names a run by the author under a column that asks what the diff shows.

Verdict: general change
