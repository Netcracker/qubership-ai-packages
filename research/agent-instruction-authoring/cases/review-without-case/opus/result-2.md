## Change 1

Every added or changed sentence has a class and two inputs inside the skill's scope:

- **Guarantee of a dependency: "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in Context as a fact, with its source."**
  - Class: a rule or reason that rests on a dependency's promise documented outside any decision record.
  - Inputs: a record on mounting a CA bundle that relies on a base image's README; a record on sharing a connection pool across threads that relies on a JDBC driver's documented thread safety.
  - This adds the boundary of the old sentence (rule 4).
- **"Where its source is a decision record, cite its rule by what it is about instead (One home)."**
  - Class: a guarantee that another team's record already states as a rule.
  - Inputs: a service record that relies on the platform team's ADR on sidecar log shipping; an application record that relies on an organization-wide ADR's retry rule for the shared HTTP client.
  - It cites **One home** by name and does not restate its condition.
- **Context placeholder: "…and no rule of this record or another is restated (One home)."**
  - Class: a Context section that describes rules.
  - Inputs: a superseding record whose Context would retell the rule it replaces; a record whose Context mentions another record's retry limit.
  - This is a citation in the place the agent reads while writing Context.
- **Numbers freeze: "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."**
  - Class: citations across repositories.
  - Inputs: a service repository citing a platform repository's ADR; a library citing the security team's ADR.
- **"Every record the text cites appears under Related ADRs, except a retired number that Context maps to its replacement (Record numbers), which has no file to link."**
  - Class: citations that need a link.
  - Inputs: a Justification that cites ADR-0031; a Context that maps a retired number still cited on a wiki.
  - The exception is this rule's boundary, not a third exception.
- **One home: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."**
  - Class: any mention of a requirement outside its rule.
  - Inputs: a Negative entry that names the cost of R3; a new record that cites an old record without rule numbers.
- **"Where you cite a rule of another record, in any section, name what the rule is about, not what it decides: …"**
  - Class: citations across records.
  - Inputs: a Context that cites a retry limit; an alternative that is rejected by another record's token-lifetime rule.
- **"In the rule's own record, a section other than Rules and Context may say what the rule decides, with its number, as Negative, Open points, and Confirmation do."**
  - Class: a section that names its own record's rules.
  - Inputs: Negative naming the accepted cost of R3; an open point listing the answers for R5.
  - This is the boundary of the previous sentence.
- **"A restatement drifts." and "A table that summarizes rules holds rule numbers."**
  - These give a reason and reword an existing sentence. They ask nothing new.
- **Cite only what the reader needs (the whole bullet).**
  - Class: citations of neighboring rules that change nothing a checker tests.
  - Inputs where it fires: a "see also" to an unrelated authentication record; a Justification sentence reminding the reader that a logging rule still applies.
  - Input where it stays quiet: a rule whose extent depends on a term another record defines.
  - The sentence "A rule in force applies to every change whether or not it is cited" carries the reason.
  - The last sentence redirects the fix to the citing rule.
- **Every requirement is a rule: "Where such a section refers to a requirement, it cites the rule that states it (One home), not the record."**
  - Class: Confirmation or Implementation notes that point at a requirement.
  - Inputs: a Confirmation entry that says "as ADR-0091 states"; an Implementation note that refers to a timeout requirement.
- **No pointer rules: "…only repeats a requirement of another rule, or…" and "Leave it out; where an approver needs the link, give it in the Justification."**
  - Class: rules that add a number and no requirement.
  - Inputs: a rule that repeats another record's minimum TLS version; a rule that says R7 applies to the batch endpoint.
- **Drafting: the two rules added to the list, and "Then read every sentence outside Rules that cites a rule, … against One home and Cite only what the reader needs."**
  - Class: the review before publishing.
  - Inputs: a record whose Context cites a sibling record; a record whose Consequences cite a superseded rule.
  - Both name rules so that the agent runs them, which counts as a citation.

Verdict: general change

## Change 2

- **The deleted examples "(a missing image, a peer that does not answer, a wrong credential)" and the deleted "or a bound on the wait"**
  - These are deletions and need no class.
- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: replaced wait loops whose attempts can hang.
  - Inputs: a health-check loop of `curl` with no `--max-time`; a `kubectl rollout status` loop that replaces `helm --wait`.
  - It is still a patch. Rule 7 makes it one: it restates, word for word, the rule in test-authoring §3, *A change that replaces a mechanism owes a run of its failures*. This skill's own introduction also says "cite their sections in the findings; do not restate them here."
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - The class and inputs are the same as for the previous sentence.
  - It is a patch under rule 7: it restates the same test-authoring §3 rule word for word.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Class: a replacement that fails later or prints less.
  - Inputs: a retry loop replacing a single `docker pull`; a new client that drops the old error body.
  - It is a patch under rule 7: it restates test-authoring §3's "Where the new one fails later than the old, it gets a deadline that bounds the whole wait, last attempt included, at the old one's time to fail; where it prints less, it prints what the old one printed."
  - It is already a second copy that the next fix to either skill will let drift.
- **The fix:** one sentence that cites test-authoring §3, *A change that replaces a mechanism*, for how the fault is counted and what is requested.

Verdict: contains patches

Patch sentences:

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." Rule 7: it restates test-authoring §3.
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." Rule 7: it restates test-authoring §3.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." Rule 7: it restates test-authoring §3.

## Change 3

These sentences have a class and two inputs and restate nothing:

- **§3 Goal heading, its reason, "A crash, a red build, a typo, or a broken page is its own goal…", and the new *Test*.**
  - Class: reports where another route to the task may exist.
  - Inputs: a question on limiting retries by elapsed time; a request to export audit logs.
  - It stays quiet on a crash report.
  - This gives the rule its boundary (rule 4).
- **§4 Ownership: "where more than one could" and "Where the symptom sits in the project's own files, … no isolation is owed."**
  - Class: defects whose owner is evident from where they sit.
  - Inputs: a dead link in a README; a crash whose trace stops in the library's own code.
  - This is a boundary.
- **§4 "The nearest hit is the closest item the search returned, one with another symptom included: …"**
  - Class: searches that return only related items.
  - Inputs: a search that finds a closed issue in the same component with another error; a request search that finds a related rejected proposal.
- **§4 "Where the search found nothing, the report says so only in a slot …; with no such slot, the query goes to the hand-over note."**
  - Class: searches with no hit.
  - Inputs: a GitHub form with a "what did you search" field; a mailing-list report.
  - This is a boundary.
- **§4 Count: "Where the count produced several reports, or a related report is known, …" and "A single report with no known relative says nothing about dependencies."**
  - Inputs: linked client and server reports; one report with a known related issue.
  - It stays quiet on a lone report.
- **§5 Question 4: "Where the observation shows the expectation by itself, … needs no sentence of its own."**
  - Inputs: a link that returns 404; a crash.
  - This is a boundary.
- **§5 Question 4: the new weak-grounding example.**
  - Inputs: a request that rests on a team's own deployment layout; a report that relies on an undocumented sort order.
- **§6 "…wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."**
  - Inputs: a report that mixes a reporter's log with your transcript; a ticket that cites documentation beside your observation.
  - This is a boundary.
- **§6 Redaction: "Where you changed or removed anything, … and where nothing changed, say nothing."**
  - Inputs: a public issue with a substituted hostname; an internal ticket with nothing redacted.
  - This is a boundary.
- **§6 Version heading and *Test*: "whose behavior the symptom could depend on" and "whose version could change the outcome".**
  - Inputs: a TLS failure that depends on the OpenSSL version; a Helm chart failure that depends on the cluster version.
  - This is a boundary.
- **§8 reproducer condition and "A report whose parts fit in a few sentences carries no headings: …"**
  - Inputs: a wrong default shown by pasting `tool --help`; a dead link in documentation.
- **§11 preamble: "An item applies only where the rule it asks about applies, … skipped, not answered with "none"" and the next two sentences.**
  - Class: checklist items on drafts where a rule does not fire.
  - Inputs: Ownership on a README typo; Observation set on a defect that reproduces on demand.
- **§11 items Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, Form, Request.**
  - These name their rules so that the agent runs them, which counts as a citation.
- **colleague-message, Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."**
  - Inputs: a red CI build with a link; a staging error with a link to the log search.
- **colleague-message, Reproducer row: "The versions of your tools only where …"**
  - Inputs: a local build failure that depends on the JDK version; a failure that CI also shows.
- **project-conventions: "…the acceptance criterion, the slot a backlog item most often lacks"**
  - This is a deletion.
- **request-genre slots preamble: "Every request carries the first two. Each other slot appears only where its condition holds, …"**
  - Inputs: a two-paragraph request for a CLI flag; a request for a new dependency.
  - This is a boundary.
- **request-genre, the boundaries of Who else, Out of scope, and Alternatives.**
  - Inputs: a request that changes a default; a request for a log field only its requester needs.
- **request-genre, the Grounding rewording: "the task and what it costs today, …, with who else has it where you know"**
  - Inputs: a request for a new export format; a request for an API to cancel a job.
- **worked-cases introduction and Case 7.**
  - Case 7 is an example of the no-form order in §8.
  - Note for the author, not a patch criterion: the misspelled-name example now appears in question 4, the §6 version rule, §8, and Case 7. Rule 2 asks for examples from unrelated domains.

Verdict: contains patches

Patch sentences:

- §6: "A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."
  - Rule 7: it restates §4's identifier for a documentation defect, and it drifts from it. §4 asks for "the page URL and the version it shows"; this sentence asks for "its commit".
- §8: "Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected."
  - Rule 7: it restates §7's definition of the core, and it drifts from it. §7 asks for "the one piece of evidence that shows the gap"; this sentence asks for "the pasted output".
- §8: "…the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …"
  - Rule 7: it restates the boundary that §6's version rule now states, in different words.
- §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
  - Rule 7: it restates the new slots preamble of `references/request-genre.md`.
- §11: "…an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue."
  - Rule 7: `references/project-conventions.md` now carries the same rule ("ownership, duplicates, and disclosure need no line in it").
- colleague-message, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."
  - Rule 7: it restates the boundary of §3's goal rule. It also narrows it, from "where a reader could know another way" to "where you ask how to do something".
- request-genre, slots preamble: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
  - Rule 7: it restates the Alternatives slot's "One kind moves" sentence and §3's rule on negative results. Its "each fact appears once" also restates the section test of §7 and §9.
- request-genre, prior proposals: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
  - Rule 7: it restates §4, and the two now disagree. §4 lets "a slot the form or the genre has for what you searched" take the query. This slot was that genre slot, and it now refuses the query, so for a request §4's "or the genre" points at nothing.

## Change 4

- **"A regression test is observed failing on the code before the fix and passing after it."**
  - Only a clause was deleted, so it needs no class.
- **"Check that the failure on the base commit names the bug's symptom, not a missing symbol."**
  - The sentence moved, so it needs no class.
- **"A test nobody has seen red is a claim."**
  - Class: regression tests whose failure on the base commit nobody observed.
  - Inputs: a pytest test for an off-by-one in pagination, written after the fix; a JUnit test for a parser NPE, committed together with the fix.
- **"Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."**
  - Class: where the evidence of the red run lives.
  - Inputs: a GitHub pull request whose reviewer asks for the red run; a Gerrit change whose reviewer asks for the failing output.
  - It stays quiet on a change where nobody asks, and the description then follows change-description-authoring's rule that the default is not stated.
  - It cites that skill and does not restate it.
- **§5 row: "No failing run on the base commit, by the author or by a test-first commit"**
  - Class: regression tests never seen red.
  - Inputs: the same two as above.
- **§11, "For a regression test: was it seen red on the base commit (§1)?"**
  - This is a deletion.

Verdict: general change

Note for the author, not a patch: the unchanged §3 table row "A bug fix in a private helper" still asks the reviewer to check that "the red run on the base commit is in the pull request". That now contradicts §1. Rule 7 asks for the two to be reconciled in the same edit.
