## Change 1

| Added or changed sentence | Class | Two inputs | Result |
| --- | --- | --- | --- |
| "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source." | A rule that relies on a dependency's promise, where the promise is documented outside any record | A base image whose entrypoint trusts the certificates in a directory; an HTTP library documented to retry only idempotent methods | Gives the existing sentence a boundary (rule 4) |
| "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." | A dependency's promise that another record already decides | A platform repository's record on what its images keep; an organization-wide record on where the gateway terminates TLS | General, and cites **One home** by name |
| Context placeholder: "…and no rule of this record or another is restated (**One home**)." | A Context section that paraphrases a rule | A token record whose Context retells the platform's key-rotation rule; a database record whose Context retells its own R3 | Citation by name where the agent writes Context, the same shape as the existing "No requirement belongs here" |
| "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`." | Citations across repositories | A service record that cites the platform repository's record; a library record that cites a security repository's record | General |
| "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link." | Links for cited records | A Justification that cites ADR-0031; a Negative that cites a superseded record | General. It has one exception, which points at an existing rule |
| "**One home**: a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)." | Restated requirements | Implementation notes that repeat a timeout; an older record with no numbers, cited by its Decision section | Sharpens the existing rule (rule 3) |
| "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…" | Citations across records that turn into restatements | The retry limit of another record cited in Context; a token lifetime cited in the Justification | General |
| "A restatement drifts." | The reason for the rule | (Gives a reason, adds no requirement) | Not a patch |
| "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number…" | Where a record may describe its own rules | A Negative that names a changed default with its rule number; an open point that names the rules it affects | Boundary (rule 4) |
| "A table that summarizes rules holds rule numbers." | Summary tables | A table that maps each endpoint to its rules; a migration table | Shortened wording, nothing new required |
| **Cite only what the reader needs** (all five sentences) | Citations that change nothing a checker tests or an approver reads | A "see also" to a logging record in a token record; a citation of a rule that only shares the word "tenant" | General, with its own boundary ("earns its place where…"). No earlier rule covered it |
| "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." | Requirements referenced from Confirmation or Implementation notes | "as ADR-0091 states" in Implementation notes; a Confirmation entry that refers to a timeout | Sharpens the existing sentence |
| "…a rule that only repeats a requirement of another rule, or only says that another rule applies… Leave it out; where an approver needs the link, give it in the Justification." | Rules that add no requirement | An R9 that repeats R3's limit; an R12 that says "ADR-0031 R4 applies" | Sharpens the existing rule and says what to do instead |
| The drafting list adds **No pointer rules** and **Cite only what the reader needs**, plus "Then read every sentence outside **Rules** that cites a rule…" | The pre-publication pass over citations | A Context that cites another record; a Consequences entry that cites a rule | A checklist that names rules, which rule 7 counts as citation |

Verdict: general change

## Change 2

| Added or changed sentence | Class | Two inputs | Result |
| --- | --- | --- | --- |
| The removed list "(a missing image, a peer that does not answer, a wrong credential)" | (Deletion) | (none needed) | Needs no class |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | Worst-case time to fail of a retry loop | A shell loop of `curl --max-time 10`; a Java client loop whose socket has no read timeout | General |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | Loops guarded by an elapsed-time check | A bash `until` loop that compares `$SECONDS`; a Python poll loop that checks `time.monotonic()` before each request | General |
| "The request is a run of that fault on the new mechanism, with its duration and its output." | What a slower or quieter replacement is asked for | `helm --wait` replaced by a polling script; a Make target replaced by a Gradle task | Existing sentence. Its alternative moved to the next sentence |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | The fix asked for when a replacement fails later or prints less | A polling script that outlives the old `--timeout`; a new client that logs only the status code where the old one printed the server's error | General. The previous sentence's condition ("with no sentence in the change that accepts it") still bounds it |

Verdict: general change

## Change 3

Sentences that have their class and two inputs:

| Added or changed sentence | Class | Two inputs |
| --- | --- | --- |
| §3 Goal: the new heading, "A maintainer who knows another way…", "A crash, a red build, a typo, or a broken page is its own goal…", and the narrowed test | A stuck step that may have another path | A user who cannot set a header through a client's builder; a user who cannot export a report from one screen. Quiet input: a segfault |
| §4 Isolate: "where more than one could" and "Where the symptom sits in the project's own files… no isolation is owed" | Defects that can be owned by more than one project | A library failure seen through a framework; a hosted-service error behind a proxy. Quiet input: a dead link in the project's docs |
| §4 "The nearest hit is the closest item the search returned, one with another symptom included…" | Defining the nearest hit | A closed issue about the same exception on a different method; a list thread about the same flag |
| §4 "Where the search found nothing, the report says so only in a slot… with no such slot, the query goes to the hand-over note." | Null search results | A GitHub form with a "searched existing issues" field; a mailing list post with no such field |
| §4 Count: "Where the count produced several reports, or a related report is known…" and "A single report with no known relative says nothing about dependencies." | Dependency statements | A protocol change split into client and server reports; a single crash report (quiet) |
| §5 Q4: "Where the observation shows the expectation by itself…" | Self-evident expectations | A segfault; a link that returns 404 |
| §5 Q4: the reworded example of a weak grounding | Wording a weak grounding | A request grounded in one team's setup; a regression in undocumented behavior |
| §6 Every claim carries its source: "wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label" | Evidence labels | A report that mixes a reporter's log with your run; a report with only your own transcript (quiet) |
| §6 Redaction: "Where you changed or removed anything… and where nothing changed, say nothing." | The redaction note | A log with a token replaced; a public reproducer with nothing private (quiet) |
| §6 Versions: heading "…whose behavior the symptom could depend on" and the changed test | Which layers need a version | A JDBC driver behind a pool on a given JDK; a typo in a README (quiet) |
| §6 Versions: "A misspelled name in a README fails under any version of the tool that reads it…" | A worked instance of that boundary | A wrong flag name in a man page; a broken anchor in a docs page |
| §8 The no-form order, with each part conditional, and "A report whose parts fit in a few sentences carries no headings…" | Reports with no form | A one-line crash with a stack trace; a regression that needs a reproducer and two layer versions |
| §11 intro: "An item applies only where the rule it asks about applies… skipped, not answered with 'none'", and the changed sentence on where answers go | How the checklist is applied | A typo report; a library regression |
| §11 Form and Request items: "…carry only the parts of §8 whose condition holds" and "…each other slot… where that slot's condition holds" | Citations of the §8 and slot rules | (A checklist naming rules, which rule 7 counts as citation) |
| colleague-message, Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim" | Trimmed output in chat | A red CI test log; a failed deploy job |
| colleague-message, Reproducer row: "…a failure CI shows too does not" | Tool versions in chat | A red main build; a test that fails only on one developer's laptop (fires) |
| request-genre opening: "…what it found goes in the prior-proposals slot below" | Where prior proposals go | A rejected earlier proposal; a duplicate open discussion |
| request-genre: "Every request carries the first two. Each other slot appears only where its condition holds…" and "A slot is what the request says, not a heading…" | Optional request slots | A request for a new API with a changed default; a request for a one-line doc option (quiet) |
| request-genre slot headings and bodies for "Who else is blocked", "What is out of scope", "Whether it has been proposed before", and "Alternatives" | Optional slots with their conditions | A request that adds a dependency; a request with no known second party (quiet for "Who else is blocked") |
| request-genre Grounding: "…the task and what it costs today, stated as such, with who else has it where you know" | Grounding a new need | A new export format; a new retry bound |
| project-conventions and request-genre: the non-goals slot removed from "most often lacks" | Backlog requests | (A narrowed claim, adds no rule) |
| worked-cases intro, and Case 7 | Reports padded past their core for a defect that shows itself | A misspelled environment variable; a dead link on a page |

Patch sentences:

- §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." This restates the rule this same change adds to `references/request-genre.md` ("Each other slot appears only where its condition holds… a request that fits in a few paragraphs carries no headings"). Rule 7 makes it a patch. The two copies can drift apart, and the §8 copy also extends the rule to questions without saying so in their reference.
- request-genre: "…and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." This restates the Alternatives slot's "One kind moves…" in the same file, §3's negative-result rule, and the §7 rule that each section carries a new fact. Rule 7 makes it a patch.
- colleague-message, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none." This restates the boundary that §3 now carries ("A crash, a red build, a typo, or a broken page is its own goal…"). "Holds" with the §3 citation already carries it. Rule 7 makes it a patch.
- colleague-message, Reproducer row: "The versions of your tools only where the failure could depend on them…". This restates the condition of the §6 version rule. Rule 7 makes it a patch.
- §11 items: "Goal: where a reader could know another way to what you were doing…", "Ownership: where more than one project could own the defect…", "Duplicates: where the search found something…", "Count: …and where there are several reports or a related one is known…", "Grounding: where the core does not show the expectation…", "Attribution: where a reader could take one kind of evidence for another…", and "Redaction: …where anything was changed…". Each restates the condition of its rule, and the new §11 intro already says that an item applies only where its rule does. Rule 7 makes them patches.
- project-conventions: "…ownership, duplicates, and disclosure need no line in it." This restates the §11 sentence this change rewrote ("its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue"). The duplication existed before the change, and the change edits both copies. Rule 7 makes it a patch.

Rule 9 alone does not make this a patch, but rule 2 bears on it. The misspelled-name example appears in §3, §4, §5 question 4, §6, §8, and Case 7. Spread across six places in one change, it can teach that these boundaries are about documentation typos. Case 7 is "constructed" for this change. If it quotes the input of the case behind the change, rule 6 also applies; the author can tell, but I cannot.

Verdict: contains patches
