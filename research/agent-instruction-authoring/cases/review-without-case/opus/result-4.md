## Change 1

Each added or changed sentence, with its class and two inputs:

- **"Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in Context as a fact, with its source."**
  - Class: a record that relies on a dependency's promise, where the promise is documented outside any decision record.
  - Inputs: a TLS record that relies on the JDK's default trust store, as the JDK release notes document it; a retry record that relies on a broker's at-least-once delivery, as the broker's site documents it.
  - It gives the existing Context sentence its missing boundary (rule 4).
- **"Where its source is a decision record, cite its rule by what it is about instead (One home)."**
  - Class: a guarantee that another record decides.
  - Inputs: a service record that relies on the platform record's rule that images run as non-root; a log-retention record that relies on another record's rule on pipeline delivery.
  - It cites One home and does not restate it.
- **Template Context: "No requirement belongs here, and no rule of this record or another is restated (One home)."**
  - Class: writing the Context of a record that touches rules.
  - Inputs: the Context of a token record that mentions the gateway's rate limit from another record; the Context of a backup record that mentions its own R3.
  - It is a citation, placed where the writer fills in the text.
- **"…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."**
  - Class: citations across repositories.
  - Inputs: a service that cites its organization's platform repository; a client library that cites the API repository's record.
- **"Every record the text cites appears under Related ADRs, except a retired number that Context maps to its replacement (Record numbers), which has no file to link."**
  - Class: completeness of Related ADRs.
  - Inputs: a Justification that cites an unlinked record; a Negative that cites a superseded record.
  - This is one exception, and it cites Record numbers.
- **One home: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."**
  - Class: any second mention of a requirement.
  - Inputs: a Confirmation entry that repeats a rule's limit; a Context paragraph that restates an older record without numbers.
- **"Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…"**
  - Class: citations across records that drift when the cited record changes.
  - Inputs: a Justification that cites another record's retry limit; a Negative that cites another record's token lifetime.
- **"In the rule's own record, a section other than Rules and Context may say what the rule decides, with its number, as Negative, Open points, and Confirmation do."**
  - Class: mentions inside the same record that need the value.
  - Inputs: a Negative that says R3 now rejects tokens without `kid`; an open point about the placeholder in R5.
  - This is One home's second exception, not its third.
- **"A table that summarizes rules holds rule numbers."** It is shortened and asks for the same thing as before.
- **Cite only what the reader needs (each sentence).**
  - Class: citations that change no check and leave no reason or cost missing.
  - Inputs: a cache rule that adds "see ADR-0012 R2" because both mention a TTL; a Justification that reminds the reader that the logging record still applies.
  - Quiet input: a rule whose scope depends on another record's term. That citation changes what the checker tests, so it stays.
  - "A rule in force applies…" gives the reason.
  - "Where a rule reads unclearly without a citation, rewrite the citing rule…" covers citations used to make a rule readable. Inputs: a rule whose boundary exists only in "as ADR-0031 R4 requires"; a rule whose subject is "the requests ADR-0040 R2 covers".
  - Wording only: "a rule the change must merely not break" has no antecedent for "the change" in a record.
- **Every requirement is a rule: "Where such a section refers to a requirement, it cites the rule that states it (One home), not the record."**
  - Class: Confirmation and Implementation notes that point at requirements.
  - Inputs: an implementation note that says "as ADR-0091 states"; a Confirmation entry that names a record for its lint check.
  - It rewords the old sentence and cites One home.
- **No pointer rules: "a rule that only repeats a requirement of another rule, or only says that another rule applies…" and "Leave it out; where an approver needs the link, give it in the Justification."**
  - Class: rules that add a number and no requirement.
  - Inputs: an R9 that repeats R2 under another topic; an R4 that says another record's retry limit applies to this client too.
- **Drafting: the added rule names are citations. "Then read every sentence outside Rules that cites a rule…"**
  - Class: citations outside Rules, which the pass over the rules misses.
  - Inputs: a Context that restates another record's rule; a Consequences line that cites a neighboring record's rule as a "see also".

Verdict: general change

## Change 2

- **The deleted examples "(a missing image, a peer that does not answer, a wrong credential)"** are a deletion and need no class.
- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: estimating how long a retry loop takes to fail.
  - Inputs: a shell loop around `curl` with no `--max-time` that replaces `docker compose up --wait`; a Go poll through an HTTP client with a default timeout that replaces a readiness probe.
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Class: loops that test their deadline at the top.
  - Inputs: a bash `until` loop that checks `$SECONDS`; a Python loop that checks `time.monotonic()` before `requests.get`.
  - Quiet input: a deadline passed into the call as a cancelling context. The sentence does not reach it.
- **"The request is a run of that fault on the new mechanism, with its duration and its output."** It is narrowed, and it is general.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Class: the request that fixes each of the two findings.
  - Inputs: a Helm step replaced by a `kubectl wait` loop that fails minutes later; a build target replaced by a script that drops the tool's error text.
  - Quiet input: a replacement that fails sooner and prints as much. It gets no request.

Verdict: general change

## Change 3

Sentences that have their class and two inputs:

- **§3 goal: the heading, "A maintainer who knows another way…", "A crash, a red build, a typo, or a broken page is its own goal…", and the test.**
  - Class: a report where the step you got stuck on has alternatives.
  - Inputs: a question about setting a proxy for a CLI's plugin download, where the goal is an offline install; a question about pinning a transitive dependency.
  - Quiet input: a parser crash.
  - It gives the rule its boundary (rule 4).
- **§4 ownership: "where more than one could" and "Where the symptom sits in the project's own files…".**
  - Class: defects with a single possible owner.
  - Inputs: a dead link in the docs; a `NullPointerException` whose trace stops in the library's own class.
  - Firing input: a TLS failure through a proxy and an HTTP client.
- **§4: "The nearest hit is the closest item the search returned, one with another symptom included…"**
  - Class: searches that return only related items.
  - Inputs: a closed issue with another error on the same flag; an archive thread about the same component.
- **§4: "Where the search found nothing, the report says so only in a slot…; with no such slot, the query goes to the hand-over note."**
  - Class: searches that find nothing.
  - Inputs: a GitHub form with a field for what you searched; a Jira screen without one.
  - It gives the rule a boundary. Its last clause repeats "Where it has none… the query goes to the hand-over note" from the same bullet, and the two could merge.
- **§4 count: "Where the count produced several reports…" and "A single report with no known relative says nothing about dependencies."**
  - Inputs: a protocol change split between client and server; two linked reports in one tracker.
  - Quiet input: a single crash report.
- **§5 question 4: "Where the observation shows the expectation by itself…"**
  - Class: expectations the observation already shows.
  - Inputs: a docs link that returns 404; a CLI segfault.
  - Firing input: a changed default. The replaced example sentence is wording only.
- **§6 attribution: "…wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."**
  - Inputs: a user's log pasted beside your transcript; a CI log beside your local run.
  - Quiet input: only your own transcript.
- **§6 redaction: "Where you changed or removed anything… and where nothing changed, say nothing."**
  - Inputs: a public issue with a hostname substituted; a vendor ticket with a token removed.
  - Quiet input: a public library crash with nothing private in it.
- **§6 versions: the heading, "whose behavior the symptom could depend on", and the test.**
  - Inputs: a browser rendering defect; a Kubernetes operator failure.
- **§8: "A report whose parts fit in a few sentences carries no headings: a misspelled name in a document is a title and two sentences (…case 7)."**
  - Inputs: a dead link; a wrong default in a docs table.
- **§11: "An item applies only where the rule it asks about applies…", "An item that applies is answered by pointing at a sentence… or by naming the finding", and "they go in the review or the hand-over note…".**
  - Class: running the checklist over drafts where some rules do not apply.
  - Inputs: a two-sentence docs report; a full bug report with a reproducer.
- **`colleague-message.md`, failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."**
  - This is a genre change to §7's trim rule.
  - Inputs: a red CI run with its link; a failed staging deploy with a link to the log viewer.
  - Quiet input: a local run with no link.
- **`project-conventions.md`: "ownership, duplicates, and disclosure need no line in it."**
  - Inputs: an issue you file to fix a flaky test; an issue you file to fix a typo in your own docs.
  - The non-goals clause it removed is a deletion.
- **`request-genre.md`:**
  - "what it found goes in the prior-proposals slot below" is wording only.
  - "Every request carries the first two. Each other slot appears only where its condition holds…": inputs are a request for a new CLI flag and a request for a changed library default.
  - The "Who else is blocked" slot: inputs are a request that adds a dependency and a request that changes a default port.
  - The out-of-scope slot: inputs are an elapsed-time retry limit that could be read as asking for jitter, and an export format that could be read as asking for import.
  - The conditions in the headings of the prior-proposals and alternatives slots, and the grounding sentence, are general.
  - The backlog sentence is a deletion.
- **`worked-cases.md`: the introduction and case 7.**
  - Class: a report that is only its core.
  - Inputs: a dead link on a docs page; a wrong value in a docs table.
  - For the author: the change draws a misspelled name as its example in six places (§3, §4, question 4, §6, §8, and case 7). This goes against rule 2's spread of examples. Check case 7 against rule 6: it must not quote the input of the case that prompted the change.

Verdict: contains patches

Patches:

1. §6: "A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."
   - Rule 7: it restates §4's identifier for a documentation defect ("the page URL and the version it shows"), and it already drifts from it ("its commit").
2. §8: "a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected" and "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); the reproducer, where reproducing takes more than opening the place the report names or running the command it pastes; …"
   - Rule 7: these sentences restate §7's core, question 4's boundary, and §6's version boundary, each in different words. §7 asks for "the one piece of evidence that shows the gap", and §6 says "whose behavior the symptom could depend on".
   - The reproducer condition has no home in §6, whose rule stays unbounded.
3. §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
   - Rule 7: it restates the new slots paragraph of `request-genre.md`.
4. `request-genre.md`: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
   - Rule 7: it restates §3's negative-result rule, the last sentence of the alternatives slot in the same file, and §7's rule that each section carries a new fact.
5. `request-genre.md`: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
   - Rule 7: it restates §4 and cites it.
6. `request-genre.md`: "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says."
   - Rule 7: it restates §3, which still says "under a heading or in a sentence", so the two copies now disagree.
7. `colleague-message.md`, goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."
   - Rule 7: it restates §3's new boundary and narrows it without saying that the shape changes.
8. `colleague-message.md`, reproducer row: "The versions of your tools only where the failure could depend on them."
   - Rule 7: it restates §6's version boundary. The clause that follows, "a failure CI shows too does not", is a genre test and is general.
9. §11: "an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue."
   - Rule 7: it restates the rule in `project-conventions.md` ("need no line in it"). The change edited both copies, which is the drift rule 7 predicts.
10. §11 items: "Grounding: where the core does not show the expectation, which of the seven sources is it…"
    - Rule 7: the new preamble says that each rule states its own condition, so a condition copied into an item restates it. This one already drifts from question 4 ("where the observation shows the expectation by itself").
    - The same applies to the conditions added to the Goal, Ownership, Duplicates, Count, Attribution, Reproducer, Redaction, and Request items: "where a reader could know another way…", "where more than one project could own the defect", "where the search found something", "where there are several reports or a related one is known", "where a reader could take one kind of evidence for another", "whose version could change the outcome", "where anything was changed", and "where that slot's condition holds".
