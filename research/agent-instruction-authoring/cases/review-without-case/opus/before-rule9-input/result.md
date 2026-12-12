## Change 1

1. "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
   - Class: a record whose rule rests on a dependency's promise that is written down outside any decision record.
   - Inputs: a TLS record that relies on a JVM's documented default trust store; a queue-consumer record that relies on a cloud queue's documented at-least-once delivery.
   - Verdict: a fix. It gives the old sentence its missing boundary (rule 4).
2. "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
   - Class: a guarantee that another record decides.
   - Inputs: a service record that relies on a platform record's rule about mTLS between pods; an application record that relies on `org/platform ADR-0012`'s rule about image signing.
   - Verdict: a fix. It is the other side of the boundary in sentence 1. "by what it is about" repeats wording from **One home**, and "cite its rule (**One home**)" would carry the same meaning.
3. Template, Context: "No requirement belongs here, and no rule of this record or another is restated (**One home**)."
   - Class: a Context section that repeats rules.
   - Inputs: the Context of a record that supersedes a rate-limit record; the Context of a database-choice record that builds on a backup record.
   - Verdict: a patch. **One home** already states this condition ("a section other than **Rules** and Context may say what the rule decides"). The placeholder now carries a second copy of it.
4. "…and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
   - Class: a citation that crosses repositories.
   - Inputs: a service repository that cites a platform repository's record; a library that cites an organization-wide standards repository.
   - Verdict: general.
5. "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
   - Class: a record cited in any section.
   - Inputs: a Justification that cites a retry record; a Negative that cites a token record in another repository.
   - Verdict: general. It has one exception.
6. "a requirement is stated once, in one rule."
   - Verdict: a rewording, so no check is needed.
7. "Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
   - Class: citing an earlier record that has no numbered rules.
   - Inputs: a legacy record written in prose; a record imported from another team.
   - Verdict: general.
8. "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides: …"
   - Class: a citation across records whose restated value would drift.
   - Inputs: a Justification that cites a retry limit; a Consequence that cites a token lifetime.
   - Verdict: general.
9. "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number, …"
   - Class: mentions of a rule inside its own record.
   - Inputs: a Negative that names the default R5 changes; an Open point that names R3's placeholder.
   - Verdict: general. It is the rule's first exception.
10. "A table that summarizes rules holds rule numbers."
    - Verdict: a rewording.
11. **Cite only what the reader needs** (all five sentences).
    - Class: a citation that changes no check and gives no reason.
    - Inputs: "see also ADR-0007" in the Context of a caching record; "ADR-0020 R3 still applies" at the end of a rule in a logging record.
    - Verdict: general. The rule stays quiet on a citation that points to the record that owns a term.
12. "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
    - Verdict: a rewording of the old sentence, so no check is needed.
13. "a rule that only repeats a requirement of another rule, or only says that another rule applies, adds a number and no requirement."
    - Class: a rule that adds no requirement of its own.
    - Inputs: "R9. ADR-0003 R2 applies to admin endpoints"; "R4. Timeouts follow ADR-0031 R4."
    - Verdict: the clause "only repeats a requirement of another rule" restates **One home** ("a requirement is stated once, in one rule").
14. "Leave it out; where an approver needs the link, give it in the Justification."
    - Class and inputs: the same as sentence 13.
    - Verdict: general.
15. The pre-publish step: it adds **No pointer rules** and **Cite only what the reader needs**, and adds "Then read every sentence outside **Rules** that cites a rule, … against **One home** and **Cite only what the reader needs**."
    - Class: citations outside Rules, across any record.
    - Inputs: the Justification of a record that cites three neighbors; the Context of a superseding record.
    - Verdict: general. Naming rules in a checklist counts as a citation.

Verdict: contains patches

- "No requirement belongs here, and no rule of this record or another is restated (**One home**)." Rule 7 makes this a patch: it restates the condition that **One home** sets for Context.
- "a rule that only repeats a requirement of another rule" in **No pointer rules**. Rule 7 makes this a patch: it restates **One home**.

## Change 2

1. "the one the old mechanism met most often, which its error handling or the CI history shows"
   - Verdict: the example list was deleted, which needs no class.
2. "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
   - Class: a replacement wait loop whose attempts block.
   - Inputs: a `kubectl rollout status` call replaced by a loop of `curl` health checks; a single JDBC connect replaced by a retry loop.
   - Verdict: a patch. It copies `test-authoring` §3 ("A change that replaces a mechanism owes a run of its failures") word for word.
3. "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
   - Class and inputs: the same as sentence 2.
   - Verdict: a patch, because it is the same copy.
4. "The request is a run of that fault on the new mechanism, with its duration and its output."
   - Verdict: a rewording ("or a bound on the wait" moves to sentence 5).
5. "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."
   - Class: a replacement that fails later or prints less.
   - Inputs: a Gradle task that replaces a Makefile target; a Go client that replaces a shell wait.
   - Verdict: a patch. It restates the deadline and output rule of `test-authoring` §3, and leaves out that rule's alternative of a reason given in the pull request.

Verdict: contains patches

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."

Rule 7 makes all three patches. They restate a rule that `test-authoring` §3 owns, and this skill's own preamble says to "cite their sections in the findings; do not restate them here." A citation of that `test-authoring` §3 rule would carry the paragraph.

## Change 3

### `SKILL.md`

1. Goal: "State the goal where the step you got stuck on may not be the only way to it", its reason, "A crash, a red build, a typo, or a broken page is its own goal…", and the narrowed test.
   - Class: a report about a step when the task has other routes.
   - Inputs: a request for a delimiter flag on a CSV exporter; a question about why a chart value cannot set two ingress hosts.
   - Verdict: a fix. It is a boundary (rule 4).
2. Ownership: "where more than one could" and "Where the symptom sits in the project's own files, … no isolation is owed."
   - Class: a defect located in one project's own artifacts.
   - Inputs: a dead link in a docs page; a panic whose trace ends in the library's own package.
   - Verdict: a fix.
3. "The nearest hit is the closest item the search returned, one with another symptom included: …"
   - Class: a search that returns related items with other symptoms.
   - Inputs: a tracker search for a timeout that returns another error in the same client; an archive search that returns a thread about a sibling flag.
   - Verdict: general.
4. "Where the search found nothing, the report says so only in a slot the form or the genre has for what you searched, …; with no such slot, the query goes to the hand-over note."
   - Class: a search that found nothing.
   - Inputs: a GitLab template with a "searched for duplicates" section; a Jira create screen with no such field.
   - Verdict: a fix.
5. Count: "Where the count produced several reports, or a related report is known, …" and "A single report with no known relative says nothing about dependencies."
   - Class: stating dependencies between reports.
   - Inputs: a protocol defect split into a client report and a server report; a report filed next to a known open issue in a sibling component.
   - Verdict: a fix.
6. Question 4: "Where the observation shows the expectation by itself, …"
   - Class: an expectation that the observation makes self-evident.
   - Inputs: a CLI segfault; a link that returns 404.
   - Verdict: a fix.
7. Question 4: the new plain-words example ("nothing in the documentation promises this; it rests on our own setup").
   - Class: stating a weak grounding.
   - Inputs: a request for a changed default grounded only in your own deployment; a request that mirrors another product.
   - Verdict: general.
8. §6: "…the report says which wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
   - Class: evidence from mixed sources.
   - Inputs: a customer's HAR file next to your own `curl` run; a colleague's CI log next to your local run.
   - Verdict: a fix.
9. "Where you changed or removed anything, … and where nothing changed, say nothing."
   - Class: the redaction notice.
   - Inputs: a public issue with substituted hostnames; a vendor ticket with a token replaced.
   - Verdict: a fix.
10. Version heading and test: "…whose behavior the symptom could depend on" and "…whose version could change the outcome".
    - Class: a layer in the chain that cannot change the outcome.
    - Inputs: a rendering bug where the OS version is irrelevant; an operator bug where the `kubectl` client version is irrelevant.
    - Verdict: a fix.
11. "A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."
    - Class: a documentation defect.
    - Inputs: a typo in a README; a wrong option name in a changelog.
    - Verdict: general, as an example.
12. §8: "Where there is no form and no guide, a defect report opens with the core (§7): …"
    - Class: a channel with no form.
    - Inputs: a report to a mailing list; an email to the maintainer of a small project.
    - Verdict: general. It rewords the old list and cites §7.
13. §8: "The parts below follow it in this order, each only where its condition holds: …"
    - Class and inputs: the same as sentence 12.
    - Verdict: the reproducer condition is new and general. The version clause, "where the symptom could depend on more than the project's files at the commit the report names (§6)", states §6's condition in different words.
14. "A report whose parts fit in a few sentences carries no headings: …"
    - Class: a short report.
    - Inputs: a typo; a wrong default in the `--help` output.
    - Verdict: general.
15. "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
    - Verdict: this restates the new slots introduction in `references/request-genre.md`.
16. §11: "An item applies only where the rule it asks about applies, …; an item whose condition the draft does not meet is skipped, not answered with 'none'." and "An item that applies is answered by pointing at a sentence … or by naming the finding."
    - Class: running the checklist over a draft where some rules do not fire.
    - Inputs: a three-line typo report; a vendor ticket with no reproducer.
    - Verdict: a fix.
17. "…an issue you file in your own repository to fix yourself is read the same way, and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue."
    - Verdict: this restates the previous sentence ("they go in the review or the hand-over note") and the changed sentence in `references/project-conventions.md` ("need no line in it").
18. Checklist items Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, Form, and Request each gain their rule's condition, such as "Goal: where a reader could know another way to what you were doing, …" and "Attribution: where a reader could take one kind of evidence for another, …".
    - Verdict: sentence 16 already makes each item take its rule's condition, so each of these is a second copy of that condition.

### `references/colleague-message.md`

19. The Goal row: "Holds where you ask how to do something and the step may not be the only way; …"
    - Verdict: this restates §3's new boundary in narrower words. "Holds" would now carry it.
20. "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."
    - Class: a chat message that links a CI run.
    - Inputs: a Slack message about a red GitHub Actions job; a message about a failed nightly deploy with a Jenkins link.
    - Verdict: general. It adapts §7 to this genre.
21. "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."
    - Class: versions in a chat message.
    - Inputs: a local-only build failure on a new JDK; a test that is red in CI too.
    - Verdict: general.

### `references/project-conventions.md`

22. "…for a request, the acceptance criterion, the slot a backlog item most often lacks."
    - Class: a request filed in a team's own backlog.
    - Inputs: a Jira story for an export button; a Linear ticket for a configuration option.
    - Verdict: general.
23. "…ownership, duplicates, and disclosure need no line in it."
    - Verdict: this is the other copy of sentence 17.

### `references/request-genre.md`

24. "…the duplicate search by finding whether someone asked before; what it found goes in the prior-proposals slot below."
    - Verdict: a rewording.
25. "Every request carries the first two." and "Each other slot appears only where its condition holds, …"
    - Class: a short request.
    - Inputs: a feature request to a library; a story in a team's own backlog.
    - Verdict: a fix.
26. "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
    - Verdict: general up to "each fact appears once". The clause after "so" restates the §3 rule on negative results and this file's own Alternatives bullet.
27. "Who else is blocked, …" (the condition in the heading and both sentences).
    - Class: a request whose cost a maintainer weighs.
    - Inputs: a request for a new public option in a library; a request to change a default timeout.
    - Verdict: a fix.
28. Out of scope: "…where the request could be read as asking for more" and its sentence.
    - Class and inputs: the same as sentence 27.
    - Verdict: a fix.
29. Prior proposals: the condition in the heading and "A link to the prior discussion and the difference in one sentence."
    - Verdict: a fix.
30. "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
    - Verdict: this restates §4's rule on a search that found nothing.
31. Alternatives: "…where you considered one a maintainer would suggest" and "…stated with why it was ruled out".
    - Verdict: a fix.
32. "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says."
    - Verdict: the edit removed "under a heading or", so this copy now disagrees with §3, which still allows a heading. Case 3 in `references/worked-cases.md` uses such a heading.
33. Grounding: "…the task and what it costs today, stated as such, with who else has it where you know."
    - Verdict: a fix.
34. Backlog: "…the acceptance criterion is the one a backlog item most often lacks."
    - Verdict: general.

### `references/worked-cases.md`

35. The introduction sentences and Case 7.
    - Class: a defect report whose parts beyond the core fail their conditions.
    - Inputs: a misspelled environment variable on a configuration page; a wrong port in a quickstart.
    - Verdict: general.
    - Rule 2 concern: the misspelled-name example now appears in Question 4, the §6 version rule, §8, and Case 7. Using a dead link or a crash in the rules themselves would keep the agent from reading them as rules about documentation typos.

Verdict: contains patches

All of the following are patches under rule 7, because each restates a rule the skill already has:

- "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." It restates the slots introduction in `references/request-genre.md`.
- "the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)". It is a second wording of §6's condition.
- "…and its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." It restates the sentence before it and `references/project-conventions.md`.
- The conditions added to the checklist items, such as "Goal: where a reader could know another way to what you were doing, …". The new §11 introduction already makes each item take its rule's condition.
- In `references/colleague-message.md`: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". It restates §3's boundary.
- In `references/request-genre.md`: "…and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." It restates §3 and the Alternatives bullet.
- In `references/request-genre.md`: "otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says". It restates §4.
- In `references/request-genre.md`: "…it belongs with the problem statement, in a sentence that says it does not fix it, as §3 of the skill says." The copy now contradicts §3.

## Change 4

1. "A regression test is observed failing on the code before the fix and passing after it."
   - Verdict: a rewording (the evidence clause was removed).
2. "Check that the failure on the base commit names the bug's symptom, not a missing symbol."
   - Verdict: the sentence was moved, which needs no class.
3. "A test nobody has seen red is a claim."
   - Class: a regression test that was never seen failing.
   - Inputs: a parser fix in Go whose test was added in the same commit as the fix; a pagination off-by-one fix in Python.
   - Verdict: general.
4. "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."
   - Class: where the evidence of a red run belongs.
   - Inputs: a pull request for a Java bug fix with green CI; a Rust fix whose reviewer asks for proof that the test fails without the fix.
   - Verdict: general. It routes the question to the skill that owns it (rule 7), and it agrees with that skill's rule that a new test failing without the change "is not stated".
5. §5 row: "No failing run on the base commit, by the author or by a test-first commit"
   - Class and inputs: the same as sentence 3.
   - Verdict: general. The column is "How it shows in the diff", and a run by the author does not show there. The run bucket of §10 is where this row is settled.
6. Checklist: "For a regression test: was it seen red on the base commit (§1)?"
   - Verdict: a citation.

Verdict: general change

The edit leaves one contradiction behind. In the §3 table, the reviewer column of the row "A bug fix in a private helper" still says "the red run on the base commit is in the pull request". That conflicts with sentence 4, and rule 7 asks for the two to be reconciled in the same edit.
