## Change 1

**Guarantee of a dependency**
- "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source." Class: a dependency guarantee documented outside any decision record. Inputs: a base image whose entrypoint loads CA certificates from a directory; an HTTP client library whose documentation promises to retry idempotent requests.
- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." Class: a guarantee that another team's record decides. Inputs: a service record that depends on a platform repository's ADR on mesh-terminated mTLS; a record that depends on an organization ADR saying the log collector redacts tokens.

**Template, Context placeholder**
- "No requirement belongs here, and no rule of this record or another is restated (**One home**)." Class: Context sections that repeat rules. Inputs: the Context of a token record that repeats its own R2; a Context that repeats another record's retry limit. It cites **One home** by name in the place where the writer fills in Context.

**Numbers freeze**
- "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`." Class: citations across repositories. Inputs: a service repository that cites the platform repository's ingress ADR; a library that cites an organization-wide crypto ADR.
- "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link." Class: cited records that have no link. Inputs: a Justification that cites ADR-0031 R4; a Negative that cites a record in another repository. It has one exception, and that exception cites its home.

**One home**
- "A requirement is stated once, in one rule." Class: any requirement. Inputs: a timeout stated in Rules and again in Implementation notes; a summary table that carries conditions.
- "Everywhere else, cite it by number (by section and a short quote where the record has no numbers)." Inputs: a citation of an older record that has no numbers; this record's Negative citing its own R3.
- "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…" Class: citations across records that copy a value. Inputs: a Justification that cites a retry limit; a Negative that cites another record's token lifetime.
- "A restatement drifts." This is a reason.
- "In the rule's own record, a section other than **Rules** and Context may say what the rule decides…" This adds the boundary that the rule was missing (rule 4). Inputs: a Negative that names the changed default of R6; a Confirmation entry that describes the test for R2.
- "A table that summarizes rules holds rule numbers." This only shortens the sentence and needs no class.

**Cite only what the reader needs**
- The first two sentences. Class: citations that change no test and no reason. Inputs: a "see also ADR-0012" in the Context of a database record; a rule that cites a logging record only because both use the word "token". The quiet input is a citation of the rule that this rule limits, which stays.
- "A rule in force applies to every change whether or not it is cited." This is a reason.
- "Where a rule reads unclearly without a citation, rewrite the citing rule rather than adding a citation." Class: rules whose meaning depends on a citation. Inputs: a client rule that says "follows ADR-0031 R4" in place of stating its retries; a structural rule that says "as in ADR-0040" in place of naming the modules.

**Every requirement is a rule**
- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." This is a patch (see below).

**No pointer rules**
- "A rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement." The "only repeats a requirement" clause is a patch (see below). The rest of the sentence is unchanged.
- "Leave it out; where an approver needs the link, give it in the Justification." Class: rules that only point at other rules. Inputs: "R7: the client follows ADR-0031 R4"; "R5: R2 applies".

**Drafting from the user's input**
- The longer list of rules in the pre-publication read names rules, so rule 7 counts it as a citation.
- "Then read every sentence outside **Rules** that cites a rule, in Context, the Justification, and the Consequences too, against **One home** and **Cite only what the reader needs**." Class: citations outside Rules. Inputs: a Context that cites another record's value; a Negative that cites the record's own rule. This step also only names rules.

Verdict: contains patches

- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." Rule 7 makes this a patch. It repeats the **One home** requirement "Everywhere else, cite it by number", and citing the record in place of the rule already breaks that requirement. Delete the sentence.
- "…a rule that only repeats a requirement of another rule…" Rule 7 makes this a patch. It repeats "a requirement is stated once, in one rule" from **One home**. Keep the original pointer clause and drop this one.

## Change 2

- The first sentence only loses its parenthetical examples. That is a deletion, so it needs no class.
- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." Class: working out how long a retry loop takes to fail when one attempt hangs. Inputs: a shell loop of `curl` against a health endpoint that replaces `kubectl wait`; a Java retry wrapper around a JDBC connect whose socket timeout is unset. It stays quiet on a replacement with no loop, because the sentence only refers to that loop's fault.
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." Class: loops that check a deadline before each attempt. Inputs: `while (( SECONDS < deadline ))` around `pg_isready`; a Go `for time.Now().Before(deadline)` loop around a dial. It stays quiet on a loop with a fixed attempt count.
- "The request is a run of that fault on the new mechanism, with its duration and its output." This sentence only loses "or a bound on the wait", which is a deletion.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." Class: the fix that a slower or quieter replacement owes. Inputs: a Makefile target replaced by a retry script that fails after 10 minutes in place of 2; a deployment step replaced by `helm --wait` that prints only "timed out". It stays quiet on a replacement that fails as fast and prints as much, and on one whose change accepts the difference in a sentence.

Verdict: general change

## Change 3

**SKILL.md §3, goal**
- "State the goal where the step you got stuck on may not be the only way to it." This adds the missing boundary (rule 4). Class: reports about one step on the way to a task that has other routes. Inputs: a question on how to make a CLI print JSON for a script; a request for a build-plugin hook to sign artifacts. The quiet input is a parser crash.
- "A maintainer who knows another way…" is a reason.
- "A crash, a red build, a typo, or a broken page is its own goal…" This is the same boundary. The changed *Test* follows it.

**§4, ownership**
- The added "where more than one could" in the heading is a boundary. Inputs: a timeout seen through a driver, a pool, and an ORM; a rendering defect that could come from the browser or from the CSS framework.
- "Where the symptom sits in the project's own files, as a typo, a dead link, or a crash whose trace stops in its code, the place the report names is the evidence, and no isolation is owed." This is a boundary. Inputs: a dead link on a docs site; an NPE whose trace ends in the library's own class.

**§4, search**
- "The nearest hit is the closest item the search returned, one with another symptom included: …" Class: searches that return only related items. Inputs: a search for an OOM in a JSON parser that finds an issue about slow parsing of the same input; a search for a broken CLI flag that finds an issue about its help text.
- "Where the search found nothing, the report says so only in a slot…; with no such slot, the query goes to the hand-over note." This is a boundary. Inputs: a GitHub form with an "I searched existing issues" field; a mailing-list report, which has no such slot.

**§4, count**
- Both sentences are a boundary. Inputs: a protocol change split between client and server; a build tool and a test framework that each own one half. The quiet input is a single typo report.

**§5, question 4**
- "Where the observation shows the expectation by itself, … the observation is the grounding and needs no sentence of its own." This is a boundary. Inputs: a link that returns 404; a crash.
- The swapped example ("nothing in the documentation promises this…") belongs to the same class as before, weak grounding.

**§6**
- "…wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label." This is a boundary. Inputs: your transcript beside a reporter's screen recording; a vendor ticket that carries a customer's log.
- "Where you changed or removed anything, …, and where nothing changed, say nothing." This is a boundary. Inputs: a log with a redacted token; a public-repository reproducer with no private names, which is the quiet input.
- The added "whose behavior the symptom could depend on" in the version heading, and the changed *Test*, are a boundary. Inputs: the JDK version in a Gradle report; the browser version in a rendering bug.
- "A misspelled name in a README fails under any version of the tool that reads it…" This is the quiet example of the same class.

**§8, no form**
- "Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected." This is a patch (see below).
- "The parts below follow it in this order, each only where its condition holds: …" This is a patch for its first two conditions (see below). The reproducer condition has a class, reproductions that are trivial. Inputs: a docs typo; a CLI error whose command is already pasted. However, that condition is stated only here, and §6 "Everything needed to reproduce is in the report", the rule it limits, still has no boundary.
- "A report whose parts fit in a few sentences carries no headings: …" Class: short reports. Inputs: a docs typo; a CLI flag rejected with its pasted output.
- "A request and a question take the slots their references name, in that order, under the same rule: …" Class: slots of the other genres. Inputs: a request for a new option; a question about a possible misuse. This is the home of the rule that request-genre.md now repeats.

**§11, preamble**
- "An item applies only where the rule it asks about applies, …; an item whose condition the draft does not meet is skipped, not answered with 'none'." Class: checklist items that do not apply. Inputs: Count on a single report; Observation set on a bug that reproduces on demand.
- "An item that applies is answered by pointing at a sentence…, or by naming the finding." The sentence on where the answers go belongs to the same class.
- "…an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." This is a patch (see below).
- The checklist items now carry the boundaries of their rules. A checklist that names a rule is a citation (rule 7).

**colleague-message.md**
- The Goal row ("Holds where you ask how to do something…; a red build, a failing test, or a broken service needs none") is a patch (see below).
- "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim." Class: chat posts with a run link. Inputs: a CI job link with the two error lines pasted; a dashboard link with a stack-trace excerpt.
- "The versions of your tools only where the failure could depend on them; a failure CI shows too does not." Class: versions in chat. Inputs: a failure only on your local Node 22; a test that CI also shows red, which is the quiet input.

**project-conventions.md**
- The removal of the non-goals is a deletion.
- "…ownership, duplicates, and disclosure need no line in it." This is a boundary. Inputs: a bug you file in your own repository before you fix it; a flaky test filed in your own repository.

**request-genre.md**
- "…what it found goes in the prior-proposals slot below." This is a pointer that reroutes to the slot.
- "Every request carries the first two." and "Each other slot appears only where its condition holds…" Class: which slots a request owes. Inputs: a request for a retry option; a request for a CLI subcommand.
- "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." This is a patch (see below).
- Moving the acceptance-criterion slot up is a move only.
- The three slot headings with conditions (who else is blocked, out of scope, prior proposals) and the new text of the who-else slot are boundaries. Inputs: a request that adds a dependency or changes a default, where the slot fires; a small option that no one else is known to need, where it stays quiet; a JSON-output request that could be read as asking for YAML as well.
- "A link to the prior discussion and the difference in one sentence." Same class as the prior-proposals slot.
- "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." This is a patch (see below).
- The Alternatives heading condition is a boundary. Inputs: a config flag that a maintainer would suggest; a plugin that a maintainer would suggest.
- "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." This is a patch (see below).
- "…the grounding is then the task and what it costs today, stated as such, with who else has it where you know." This is a boundary. Inputs: a new export format that only you need; a bulk API that two teams need.
- The change to the backlog sentence is a deletion.

**worked-cases.md**
- The intro sentences describe the file. Case 7 is an example of one class, a report that is only its core. Inputs: a docs misspelling; a dead link.

Verdict: contains patches

- "Where there is no form and no guide, a defect report opens with the core (§7): what you did and what you observed, with the pasted output, and what you expected." Rule 7 makes this a patch. It repeats the definition of the core from §7, and the copy has already drifted: §7 says "what you did or observed, what you expected or ask for, and the one piece of evidence that shows the gap". Write "opens with the core (§7)".
- "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …" Rule 7 makes this a patch. It repeats the conditions of §5 question 4 and of the §6 version rule, and the second condition is already worded differently from §6. Cite those rules without their conditions. The reproducer condition should move into §6.
- "…an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." Rule 7 makes this a patch. It is a second copy of project-conventions.md ("ownership, duplicates, and disclosure need no line in it"). This change edits both copies, and they now say different things.
- The colleague-message.md Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". Rule 7 makes this a patch. The §3 rule now carries that boundary itself, so "Holds" was enough.
- "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." Rule 7 makes this a patch. It repeats three rules that already exist: the no-headings rule of §8, the "fact absent from every earlier section" rule of §7 and §9, and the placement of a negative result that the Alternatives slot and §3 already state.
- "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." Rule 7 makes this a patch. It repeats the new null-search rule of §4 and its condition. Cite §4 alone.
- "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." Rule 7 makes this a patch. It repeats the §3 negative-result rule, and the copy has drifted: §3 still allows "under a heading or in a sentence".

One more finding that is not a patch under rule 9: the misspelled-name example now appears in §5 question 4, the §6 version rule, §8 twice, and case 7. Rule 2 asks for examples from unrelated domains. If case 7's draft, with its five headings, reproduces the input of a case, rule 6 also applies. Only the author can check that.
