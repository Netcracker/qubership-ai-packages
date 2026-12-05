## Change 1

1. "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
   - **Class:** a record whose rule rests on a promise that a dependency documents outside any record.
   - **Inputs:** a record on outbound TLS that relies on a JDK's documented default trust store; a record on event retries that relies on a Kafka client's documented idempotent producer.
   - **Result:** this sentence gives the existing guarantee rule its missing boundary, so it is a fix (rule 4).
2. "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
   - **Class:** a record whose rule rests on a guarantee that another team's record decides.
   - **Inputs:** a service record that relies on a platform repository's record on TLS termination at the ingress; a record that relies on an organization-wide record on at-least-once delivery.
   - **Problem:** "by what it is about" restates the condition of **One home** next to the citation.
3. Template, Context: "…and no rule of this record or another is restated (**One home**)."
   - **Class:** the Context of any record that mentions rules.
   - **Inputs:** the Context of a pagination record that mentions another record's rate limit; the Context of a superseding record that describes what it replaces.
   - **Problem:** the sentence states the Context limit that **One home** already sets, so it restates that rule instead of only citing it.
4. Numbers freeze: "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
   - **Class:** a citation across repositories.
   - **Inputs:** a service record that cites a base-image rule in the platform repository; a library record that cites a licensing rule in an organization's standards repository.
   - **Result:** general.
5. "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
   - **Class:** a record cited anywhere in the text.
   - **Inputs:** a Justification that cites another record's retry limit; a Negative item that cites the record this one partly supersedes.
   - **Result:** general. The exception is its boundary.
6. One home: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
   - **Class:** any mention of a requirement outside its rule.
   - **Inputs:** a Confirmation entry for R3; a citation of an older record that has no numbers.
   - **Result:** general.
7. "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…"
   - **Class:** a citation of another record's rule.
   - **Inputs:** a Justification that cites the token lifetime rule of an auth record; a Context that cites a platform record's egress rule.
   - **Result:** general. "A restatement drifts." gives the reason.
8. "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number…"
   - **Class:** mentions of a rule within its own record.
   - **Inputs:** a Negative item saying that R5 changes the default timeout; an open point that asks for the count R4 needs.
   - **Result:** this sentence gives **One home** its boundary, so it is a fix (rule 4).
9. "A table that summarizes rules holds rule numbers."
   - **Class:** a summary table.
   - **Inputs:** a migration record's table from endpoints to rules; a table in Confirmation.
   - **Result:** general.
10. **Cite only what the reader needs**, all four sentences.
    - **Class:** a citation in any section of a record.
    - **Inputs:** a logging record that cites a token record because both mention tokens, which the bullet leaves out; a Justification that cites a neighboring rule as the reason for a 30-second timeout, which the bullet keeps. For the last sentence: a cache record whose rule leans on "as ADR-0050 defines it" to make sense; a queue record whose rule only reads correctly with a pointer.
    - **Result:** general.
11. Every requirement is a rule: "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
    - **Class:** a requirement that Implementation notes or Confirmation mentions.
    - **Inputs:** an Implementation note about R6; a Confirmation entry that refers to another record's rule.
    - **Problem:** the sentence's whole content is the "Everywhere else, cite it by number" of **One home**.
12. No pointer rules: "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement."
    - **Class:** a rule with no requirement of its own.
    - **Inputs:** "R9. Tokens are validated as R2 requires" in an API record; "R7. ADR-0031 R4 applies" in a batch record.
    - **Problem:** the added clause about repeating a requirement restates the "stated once, in one rule" of **One home**.
    - **Result:** "Leave it out; where an approver needs the link, give it in the Justification." is general.
13. Pre-publish pass.
    - **Result:** the added names in the list are citations. "Then read every sentence outside **Rules** that cites a rule…" is general. Its inputs are the Context of a superseding record and the Negative item of a record that changes a default.

Verdict: contains patches

- "Where its source is a decision record, cite its rule by what it is about instead (**One home**)." This restates the condition of **One home** instead of only citing it (rule 7).
- "No requirement belongs here, and no rule of this record or another is restated (**One home**)." This restates the limit that **One home** sets on Context (rule 7).
- "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record." This restates **One home** (rule 7).
- "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement." The clause on repeating a requirement restates **One home** (rule 7).

## Change 2

1. "…on two faults: the one the old mechanism met most often, which its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt waits longest."
   - **Change:** only the example list was removed.
   - **Class:** a change that replaces a mechanism.
   - **Inputs:** a docker-compose healthcheck replaced by a shell loop around `pg_isready`; a blocking HTTP client replaced by one with retries.
   - **Result:** general.
2. "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
   - **Class:** a loop that waits on a call it does not bound.
   - **Inputs:** `until curl …; do sleep 5; done` without `--max-time`; a Java loop around `HttpClient.send` with a request timeout set.
   - **Result:** general.
3. "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
   - **Class:** a loop whose deadline is checked between attempts.
   - **Inputs:** a bash loop that tests `$SECONDS` at its top; a Go loop that checks `time.Now().After(deadline)` before each dial.
   - **Result:** general.
4. "The request is a run of that fault on the new mechanism, with its duration and its output."
   - **Class:** a replacement that fails later or prints less.
   - **Inputs:** a `kubectl rollout status` call replaced by a polling script; a Gradle task replaced by a script that drops stderr.
   - **Result:** general.
5. "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
   - **Class:** the two kinds of finding the paragraph names.
   - **Inputs:** the polling script above, which fails later; the script that drops stderr, which fails more quietly.
   - **Result:** general.

Verdict: general change

## Change 3

**`SKILL.md`**

1. §3: "State the goal where the step you got stuck on may not be the only way to it."
   - **Class:** a report about a step that blocks a task.
   - **Inputs:** a CLI that rejects a glob when the user wanted to exclude files; a question about setting a header when the user wanted authentication.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4). The quiet-case sentence ("A crash, a red build, a typo, or a broken page is its own goal…"), the reason, and the revised test are part of the same fix. The quiet cases are a driver segfault and a dead docs link.
2. §4: "where more than one could" and "Where the symptom sits in the project's own files, … no isolation is owed."
   - **Inputs:** a parser exception whose trace ends in the library; a broken anchor on the project's site.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4).
3. §4: "The nearest hit is the closest item the search returned, one with another symptom included…"
   - **Inputs:** a search for a client timeout that returns a different timeout issue; a rendering search that returns the same component in another browser.
   - **Result:** general.
4. §4: "Where the search found nothing, the report says so only in a slot …; with no such slot, the query goes to the hand-over note."
   - **Inputs:** a GitHub form with a "searched existing issues" field; a mailing-list post.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4).
5. §4: "Where the count produced several reports, or a related report is known…" and "A single report with no known relative says nothing about dependencies."
   - **Inputs:** a protocol change that spans client and server; a lone crash report.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4).
6. §5, question 4: "Where the observation shows the expectation by itself, … needs no sentence of its own."
   - **Inputs:** a link that returns 404; a CLI crash with its trace.
   - **Result:** this gives the question its boundary, so it is a fix (rule 4). The new example wording is general.
7. §6: "…the report says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
   - **Inputs:** a report that mixes a user's log with your own run; a report that holds only your transcript.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4).
8. §6, redaction: "Where you changed or removed anything, … and where nothing changed, say nothing."
   - **Inputs:** a public report with a renamed internal service; a report on a public library with nothing removed.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4).
9. §6, versions: the new title, "A misspelled name in a README fails under any version…", and the revised test.
   - **Class:** a defect whose outcome no layer's version changes.
   - **Inputs:** a misspelled flag in a README; a wrong default stated on a docs page.
   - **Result:** this gives the rule its boundary, so it is a fix (rule 4).
10. §8: "Where there is no form and no guide, a defect report opens with the core (§7)…"
    - **Inputs:** a CLI crash in a repository without templates; a misspelled name on a docs page.
    - **Result:** general.
11. §8: "The parts below follow it in this order, each only where its condition holds: …"
    - **Class:** the order of a report filed without a form.
    - **Inputs:** a CLI crash in a repository without templates; a misspelled name on a docs page.
    - **Problem:** the sentence carries the conditions of §5 question 4 and of §6 in its own words. The §6 condition has already drifted: "more than the project's files at the commit the report names" is not "every layer … whose behavior the symptom could depend on". The reproducer's condition exists only here, while the §6 rule "Everything needed to reproduce is in the report" has no condition.
12. §8: "A report whose parts fit in a few sentences carries no headings…"
    - **Inputs:** a typo report; a one-line crash with its trace.
    - **Result:** general.
13. §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
    - **Class:** request and question reports.
    - **Problem:** the sentence restates the new opening of the slots section of `request-genre.md`.
14. §11 opening paragraph.
    - **Class:** applying the checklist.
    - **Inputs:** a typo report that skips the Ownership item; a team backlog bug.
    - **Result:** general. The changed checklist items name the rules they ask about, so they are citations.

**`references/colleague-message.md`**

15. Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."
    - **Class:** chat messages that ask how to do something.
    - **Problem:** the row restates the condition of the §3 goal rule in other words, which have already drifted: "where you ask how to do something" is not "where a reader could know another way".
16. Output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
    - **Inputs:** a failing unit test in CI; a failed deploy pipeline.
    - **Result:** general.
17. Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."
    - **Inputs:** a build that fails only with a local JDK; a test that is red in CI too.
    - **Result:** this gives the row its boundary, so it is a fix (rule 4).

**`references/project-conventions.md`**

18. "…the acceptance criterion, the slot a backlog item most often lacks."
    - **Inputs:** a backlog feature item; a backlog change request.
    - **Result:** general.
19. "…ownership, duplicates, and disclosure need no line in it."
    - **Inputs:** a bug you file in your own repository; a refactoring task you file there.
    - **Result:** this gives the rule its boundary, so it is a fix (rule 4).

**`references/request-genre.md`**

20. "…what it found goes in the prior-proposals slot below."
    - **Inputs:** a request with an earlier rejected proposal; a request that repeats an open discussion.
    - **Result:** general.
21. "Every request carries the first two." and "Each other slot appears only where its condition holds…"
    - **Inputs:** a two-paragraph request for a CLI flag; a request that changes a default.
    - **Result:** this gives the slots their boundary, so it is a fix (rule 4).
22. "A slot is what the request says, not a heading: … and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
    - **Class:** short requests.
    - **Problem:** the clause about a setting that does not serve you restates the Alternatives slot's "One kind moves" and the negative-result rule of §3.
23. The conditions on "Who else is blocked", "What is out of scope", and "Alternatives".
    - **Inputs:** a request that adds a dependency; a request for a documentation example.
    - **Result:** these give each slot its boundary, so they are fixes (rule 4).
24. "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
    - **Class:** recording the search in a request.
    - **Problem:** this restates §4 and has already drifted from it. §4 puts a null query into any slot the form or the genre has for it, and this slot is the genre's own slot.
25. Grounding: "…the grounding is then the task and what it costs today, stated as such, with who else has it where you know."
    - **Inputs:** a request for a new export format; a request for a new API.
    - **Result:** general. The backlog sentence is general too.

**`references/worked-cases.md`**

26. The new intro and Case 7.
    - **Class:** a report that is only its core.
    - **Inputs:** a misspelled variable name on a docs page; a dead link in a README.
    - **Result:** general.

Verdict: contains patches

- "The parts below follow it in this order, each only where its condition holds: what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6); …" This restates the conditions of §5 question 4 and §6, and the copy of §6 has already drifted (rule 7).
- "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." This restates the opening of the slots section of `request-genre.md` (rule 7).
- "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none" (colleague-message, Goal row). This restates the condition of the §3 goal rule in drifted words (rule 7).
- "…and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." This restates the Alternatives slot's "One kind moves" and the negative-result rule of §3 (rule 7).
- "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." This restates §4, and the restatement already disagrees with it (rule 7).
