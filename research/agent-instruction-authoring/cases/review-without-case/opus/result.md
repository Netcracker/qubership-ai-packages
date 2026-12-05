## Change 1

- **"Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in Context as a fact, with its source."**
  - Class: a record that relies on a promise a dependency documents outside any decision record.
  - Inputs: a record on TLS between services that relies on a base image's entrypoint loading CA certificates; a record on retries that relies on an HTTP client library's documented handling of idempotent methods.
- **"Where its source is a decision record, cite its rule by what it is about instead (One home)."**
  - Class: a guarantee that a record of the dependency's own team settles.
  - Inputs: a service record that relies on the platform repository's record on the gateway stripping forwarded headers; a record that relies on an organization-wide record's log retention period.
- **Template, Context placeholder: "…and no rule of this record or another is restated (One home)."**
  - Class: Context paragraphs that repeat a rule.
  - Inputs: a Context that repeats the record's own R2 timeout; a Context that paraphrases a neighboring record's rule on token audiences.
  - It names **One home** at the point where the writer fills Context and agrees with its condition, so it counts as a citation, not a second copy.
- **"…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."**
  - Class: citations across repositories.
  - Inputs: a service record that cites the platform repository's egress rule; a library record that cites the security repository's rule on approved algorithms.
- **"Every record the text cites appears under Related ADRs, except a retired number that Context maps to its replacement (Record numbers), which has no file to link."**
  - Class: citations in any section that lack a link.
  - Inputs: a Justification that cites ADR-0031 with no entry under Related ADRs; a Negative that cites another record's key rotation rule.
  - The exception is the rule's boundary, and it is the rule's first exception.
- **One home: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."**
  - Class: second statements of a requirement.
  - Inputs: Implementation notes that repeat R3's size limit; a record that cites an older record that has no rule numbers.
- **"Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…"**
  - Class: citations that carry a copy of the cited value.
  - Inputs: a Context that says another record "allows three retries"; a Negative that gives another record's rotation period in days.
- **"In the rule's own record, a section other than Rules and Context may say what the rule decides, with its number, as Negative, Open points, and Confirmation do."**
  - This sentence is a boundary, a fix under rule 4.
  - Inputs: a Negative that says R6 rejects tokens without `kid`, so old clients fail; an open point that asks for R3's timeout.
  - Quiet input: a Context that restates R2.
- **"A table that summarizes rules holds rule numbers."** This is a reword of the old sentence and changes nothing it asks.
- **Cite only what the reader needs, first sentence and the list of citations to leave out.**
  - Class: citations that change neither what a checker tests nor what an approver learns.
  - Inputs: a rule in a caching record that ends "see also ADR-0012"; a Justification that reminds the reader that the logging record still applies.
  - Quiet input: a citation of a term that another record defines, which changes what the checker tests.
- **"A rule in force applies to every change whether or not it is cited."** This is the reason for the rule. Its inputs are the two above.
- **"Where a rule reads unclearly without a citation, rewrite the citing rule rather than adding a citation."**
  - Class: rules that lean on another record for their subject.
  - Inputs: a rule about "such tokens" where only another record defines them; a rule that reads "as with ADR-0040, imports…".
- **Every requirement is a rule: "Where such a section refers to a requirement, it cites the rule that states it (One home), not the record."**
  - Class: Confirmation and Implementation notes that point at a whole record.
  - Inputs: a Confirmation entry that says "the lint enforces ADR-0040"; an Implementation note that says "as ADR-0091 requires".
  - It names **One home** and agrees with it, so it is a citation.
- **No pointer rules: "a rule that only repeats a requirement of another rule, or only says that another rule applies… Leave it out; where an approver needs the link, give it in the Justification."**
  - Class: rules that add a number and no requirement.
  - Inputs: R9 copying R2 under another topic; R4 "ADR-0091 R3 applies to this service".
  - This sharpens an existing rule and adds the action (drop the rule, put the link in the Justification). It does not stand beside **One home** as a second rule.
- **Before you publish: the added names in the list, and "Then read every sentence outside Rules that cites a rule… against One home and Cite only what the reader needs."**
  - The names in the list are citations.
  - Class of the new pass: citations outside Rules.
  - Inputs: a Context that restates another record's rule; a Consequences entry with a "see also".

Verdict: general change

## Change 2

- **First sentence, with the parenthetical "(a missing image, a peer that does not answer, a wrong credential)" removed.** This is a deletion, and it changes nothing the sentence asks.
- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: estimating the time to fail of a mechanism that waits in a loop.
  - Inputs: a shell loop of `curl` with no `--max-time` that replaces `kubectl wait`; a Testcontainers wait strategy left at its default timeout that replaces a Compose healthcheck.
  - Quiet input: a replacement that makes one call and does not loop, where the clause about the loop fault already keeps the sentence off.
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Class: loops bounded by a deadline that is checked between attempts.
  - Inputs: a bash loop that tests `$SECONDS` before each `pg_isready`; a Python loop that checks `time.monotonic()` before each `requests.get(timeout=30)`.
- **"The request is a run of that fault on the new mechanism, with its duration and its output."** This is the old sentence with "or a bound on the wait" removed. The bound moves to the next sentence.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Class: what to request when a replacement fails later or prints less.
  - Inputs: a retry loop that gives up after 10 minutes where the old Helm `--wait` failed at 2; a client swap that logs "connection failed" where the old client printed the HTTP status.
  - Quiet input: a replacement that fails sooner and prints the same. The preceding sentence's condition keeps this one off there.

Verdict: general change

## Change 3

Sentences with a class and two inputs:

- **§3, "State the goal where the step you got stuck on may not be the only way to it", its reason, and its Test.**
  - Class: reports where the reporter is stuck on one route to a task.
  - Inputs: a request for a per-call timeout where the goal is to bound total latency; a question about making a color picker take hexadecimal values.
- **§3, "A crash, a red build, a typo, or a broken page is its own goal…"** This is the rule's missing boundary, a fix under rule 4.
  - Inputs: a segfault in `tool build`; a docs link that returns 404.
- **§4, Isolate: the heading clause "where more than one could".**
  - Class: symptoms seen through a stack.
  - Inputs: a TLS failure through a driver, a proxy, and a server; a serialization error through a framework and a library.
- **§4, Isolate: "Where the symptom sits in the project's own files… no isolation is owed."** This is a boundary.
  - Inputs: a dead link in a README; an exception whose trace stays inside the project's code.
- **§4, Search: "The nearest hit is the closest item the search returned, one with another symptom included…"**
  - Class: what a search result means for the report.
  - Inputs: a tracker search that returns a closed issue on another symptom of the same reporter; a list-archive thread about a neighboring option.
- **§4, Search: "Where the search found nothing, the report says so only in a slot… with no such slot, the query goes to the hand-over note."**
  - Inputs: a GitHub form with a "searched existing issues" field; a mailing-list report with no such slot.
- **§4, Count: "Where the count produced several reports, or a related report is known…" and "A single report with no known relative says nothing about dependencies."** These are a boundary.
  - Inputs: a protocol change split into a client report and a server report; a build-tool and framework split.
  - Quiet input: one report with no relative.
- **§5, question 4: "Where the observation shows the expectation by itself…"** This is a boundary.
  - Inputs: a crash; a 404 link.
  - The changed example of a weak grounding changes nothing the rule asks.
- **§6, "…says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."** This is a boundary.
  - Inputs: a report that mixes a user's recording with your transcript; a report that has only your own run.
- **§6, redaction: "Where you changed or removed anything… and where nothing changed, say nothing."** This is a boundary.
  - Inputs: a log with a bearer token replaced; a public reproducer with nothing private in it.
- **§6, versions: the heading clause "whose behavior the symptom could depend on" and the changed Test.** These are a boundary.
  - Inputs: a rendering defect that depends on the browser version; a crash that differs by JDK.
- **§8, "A report whose parts fit in a few sentences carries no headings…"**
  - Class: short reports.
  - Inputs: a dead link; a typo in a CLI help text.
- **§11, the opening sentences on items that apply, how they are answered, where answers go, and the issue you file to fix yourself.**
  - Class: checklist items whose rule has a condition.
  - Inputs: the Observation set item on a report that has a reproducer; the Ownership item on an issue for a flaky test you will fix.
- **§11, the changed checklist items.** These name the rules they check, so they are citations.
- **colleague-message.md, Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."**
  - Class: chat messages that link a run.
  - Inputs: a red build on main; a failed deploy job.
- **colleague-message.md, Reproducer row on versions.**
  - Class: version rules in chat.
  - Inputs: a failure that appears only on your local JDK; a failure that CI shows too.
- **project-conventions.md, the acceptance-criterion sentence and "ownership, duplicates, and disclosure need no line in it".**
  - Class: backlog items.
  - Inputs: a Jira story; an issue you open to fix your own service.
- **request-genre.md, "Every request carries the first two" and "Each other slot appears only where its condition holds…"**
  - Class: short requests.
  - Inputs: a request for a config option; a request for a new export format.
- **request-genre.md, the conditions on Who else is blocked, Out of scope, Prior proposals, and Alternatives.** These are boundaries.
  - Inputs: a request that adds a dependency; a request for one CLI flag.
- **request-genre.md, the Grounding sentence on a new need, the backlog sentence, and the reworded duplicate-search sentence.**
  - Class: requests with no documented promise behind them.
  - Inputs: a new export format; a new API for a niche workflow.
- **worked-cases.md, the intro and Case 7.**
  - Class: reports that are only their core.
  - Inputs: a misspelled variable on a config page; a dead link in a tutorial.

Patches:

1. **"A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."**
   - Rule 7: it restates the identifier §4 already sets for a documentation defect ("the page URL and the version it shows"), and in other words.
   - The heading's new condition already covers the class, so this sentence adds only one input.
2. **"Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected."**
   - Rule 7: it cites §7 and then restates the core in a second wording. §7 says "what you expected or ask for, and the one piece of evidence that shows the gap".
3. **"The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …"**
   - Rule 7: it restates the conditions of §5 question 4 and of the §6 version rule, and the §6 one in different words.
4. **"A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."**
   - Rule 7: it copies the new preamble of `references/request-genre.md`, "The slots".
   - For a question it does nothing, because the slots in `references/question-and-support-ticket.md` carry no conditions.
5. **colleague-message.md, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."**
   - Rule 7: "Holds" already brought in the new condition of §3. The row restates that condition in other words and repeats its list of examples.
6. **request-genre.md: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."**
   - Rule 7: the clause about the setting restates the negative-result sentence of the Alternatives slot in the same file, and §3 of the skill. "Each fact appears once" restates §7's rule that each section adds a fact.

The misspelled-name input recurs as the example in §3, §4, §5, §6, §8, and in the "constructed" Case 7. Rule 2 asks for examples from unrelated inputs, so these should be varied. Rule 9 does not make that a patch.

Verdict: contains patches
