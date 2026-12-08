## Change 1

- Dependency guarantees from sources outside decision records: the changed sentence distinguishes facts from external sources. Inputs: a base image’s certificate behavior; a platform’s networking guarantee.
- Dependency guarantees sourced from decision records: the new sentence directs a citation by subject. Inputs: a retry policy in another ADR; a trust-store guarantee in another ADR.
- Context template: the changed sentence addresses requirements and rule restatements in Context. Inputs: a record that repeats its own retention rule; a record that repeats another ADR’s timeout.
- Cross-repository rule citations: the changed sentence identifies a rule and its repository. Inputs: an ADR citing a rule in its own repository; an ADR citing a rule in a platform repository.
- Related ADR links: the added sentence covers cited records and retired numbers. Inputs: a citation to an existing ADR; a retired number mapped to its replacement.
- One home: the changed sentence states that each requirement has one rule. Inputs: a timeout requirement; a dependency constraint.
- Citation by number or by section and quote: the changed sentence covers references to numbered and unnumbered records. Inputs: an ADR with numbered rules; an older ADR with only prose sections.
- Cross-record citation content: the new sentence covers how to identify another record’s rule without restating its decision. Inputs: a retry limit; an encryption requirement.
- Restatement drift: the new sentence gives the reason for the citation rule. Inputs: two records describing a retry limit; two records describing a supported protocol.
- Statements outside Rules in the same record: the new sentence permits a numbered explanation in specified sections. Inputs: a consequence of a changed default; a confirmation of a storage rule.
- Summary tables: the changed sentence specifies what a table summarizing rules contains. Inputs: a table of layer constraints; a table of behavior rules.
- Citation necessity: the new sentences cover citations needed for checks, reasons, or costs, and citations that add no such information. Inputs: a rule whose exception depends on another rule; a “see also” citation to an unrelated neighboring record.
- Rules in force: the new sentence explains that a rule applies without a reminder citation. Inputs: an accepted security rule; an accepted deployment rule.
- Unclear rules: the new sentence directs a rewrite when a rule relies on a citation for clarity. Inputs: an ambiguous retry rule; an ambiguous access-control rule.
- Requirements outside Rules: the changed sentence specifies the citation used when another section refers to a requirement. Inputs: a confirmation entry for a timeout; an implementation note for a data format.
- Pointer rules: the changed sentences cover rules that repeat another requirement and where to put a link an approver needs. Inputs: a rule repeating an access requirement; a rule saying another ADR’s dependency rule applies.
- Publication review: the changed sentence adds the pointer and citation rules to the review of rules. Inputs: a new ADR about authentication; a new ADR about release configuration.
- Review of citations outside Rules: the new sentence covers citations in prose sections. Inputs: a Justification citing a security rule; a Consequence citing a migration rule.

Patches:

- “No requirement belongs here, and no rule of this record or another is restated (**One home**).” Rule 7: the template restates **One home** rather than citing it.
- “Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record.” Rule 7: **One home** already requires citations by rule number or, for unnumbered records, by section and quote.

Verdict: contains patches

## Change 2

- Fault selection for a replacement mechanism: the changed sentence covers the old mechanism’s frequent fault and, for loops, the longest attempt. Inputs: a replacement deployment wait; a replacement build client.
- Attempt timeouts: the new sentence covers configured, default, and absent timeouts. Inputs: a polling command with a default timeout; a network call with no timeout.
- Deadline overrun: the new sentence covers a deadline checked before each attempt. Inputs: a readiness polling loop; a retrying deployment client.
- Evidence requested for a fault: the changed sentence asks for the replacement’s duration and output. Inputs: a missing image; an unresponsive peer.
- Remedy for a later or quieter failure: the new sentence specifies the requested deadline or output. Inputs: a slower readiness wait; a client that omits the old diagnostic.

Patches:

- “On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning.” Rule 7: it restates `test-authoring` §3’s rule for the longest-attempt fault.
- “Count a deadline checked before each attempt as overrun by up to one attempt and one sleep.” Rule 7: it repeats the same rule in `test-authoring` §3.
- “For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output.” Rule 7: `test-authoring` §3 already specifies these remedies and permits a reason instead.

Verdict: contains patches

## Change 3

- Goal boundary and test: the changed sentences cover tasks for which the failed step is only one possible route, and self-contained failures. Inputs: a user blocked from exporting data; a typo on a configuration page.
- Ownership boundary: the changed heading and added sentence cover defects with one evident owner and those requiring isolation. Inputs: a broken link in the project’s own documentation; a failure across a client and server.
- Nearest search hit: the added sentence defines the closest returned item. Inputs: a search returning a report with a related symptom; a search returning a related feature request.
- Empty duplicate search: the changed sentence places the result and query according to the available field. Inputs: a form with a search field; a form with no search field.
- Report dependencies: the changed sentences limit dependency statements to related reports. Inputs: linked client and server reports; one isolated documentation defect.
- Grounding shown by the observation: the added sentence covers observations that establish the expectation themselves. Inputs: a crash; a misspelled name beside its correct spelling.
- Weak grounding example: the changed sentence covers expectations based on an undocumented local practice. Inputs: reliance on an undocumented default; reliance on an undocumented output format.
- Evidence attribution: the changed sentence requires labels where evidence sources could be confused. Inputs: pasted output produced by the author; a reporter’s log mixed with the author’s reproduction.
- Redaction disclosure: the changed sentence makes the disclosure conditional on changes. Inputs: a transcript with substituted hostnames; an unchanged public log.
- Version scope and its test: the changed sentences cover versions that can affect the symptom. Inputs: a runtime-dependent application failure; a misspelling in a versioned README.
- README example: the added sentence illustrates a symptom independent of the reading tool’s version. Inputs: a misspelled environment variable; a misspelled command option.
- Report without a form: the changed sentences cover the core, conditional parts, headings, form order, and request or question slots. Inputs: a two-sentence documentation defect; a longer defect with a reproducer and workaround.
- Checklist applicability and answers: the changed sentences cover conditional items, findings, and where reviewer answers go. Inputs: a report with no workaround; a report with a redacted transcript.
- Own-repository issue: the changed sentence places applicable checklist answers in the hand-over note. Inputs: a self-assigned code defect; a self-assigned documentation defect.
- Checklist questions for goal, ownership, duplicates, count, grounding, attribution, reproducer, redaction, form, and request: each names or applies the corresponding revised rule. Inputs: a short standalone typo report; a multi-project failure with linked reports.
- Colleague-message goal: the changed table entry applies the goal boundary to a shared-context message. Inputs: a request for another way to configure a service; a notice that a build is red.
- Colleague-message output: the added sentence covers excerpts backed by a run link. Inputs: a failing CI test; a failed deployment job.
- Colleague-message versions: the added sentence covers tool versions relevant to the failure. Inputs: a local compiler failure; a failure reproduced by CI.
- Own-backlog acceptance criterion: the changed sentence identifies the request slot still required. Inputs: a request for an export option; a request for a deployment capability.
- Own-backlog issue: the changed sentence covers the durable information an issue filed for oneself needs. Inputs: a self-assigned broken test; a self-assigned documentation error.
- Request duplicate-search introduction: the changed sentence directs search results to the prior-proposals slot. Inputs: a related feature proposal; an earlier rejected request.
- Request slots: the added sentences distinguish mandatory slots, conditional slots, headings, and repeated facts. Inputs: a short feature request; a longer request with a considered alternative.
- Request impact and cost: the changed sentences cover known affected parties and costly changes. Inputs: an API addition affecting several users; a default change with one known requester.
- Request scope: the changed heading and sentence cover requests that could imply adjacent work. Inputs: a request for an export format; a request for a retry limit.
- Prior proposals: the changed heading and sentences cover search results and required search fields. Inputs: a request with a related prior discussion; a form requiring the search query.
- Alternatives: the changed heading and sentences cover considered alternatives and failed settings. Inputs: an alternative storage backend; a setting that fails to solve a timeout problem.
- New-need grounding: the changed sentence covers a request without a documented promise. Inputs: a new reporting capability; a new deployment workflow.
- Backlog request: the changed sentence identifies the acceptance criterion as a common missing slot. Inputs: a request for a new filter; a request for an export option.
- Worked-case introduction: the changed sentences distinguish accepted examples from the constructed short example. Inputs: a report with a full reproducer; a short documentation defect.
- Worked case 7: its added sentences and example illustrate a short report, its grounding, omitted material, and hand-over. Inputs: a misspelled environment variable; a misspelled configuration key.

Patches:

- “The goal, not only the step (§3) | Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none” Rule 7: this restates the goal rule and its boundary from §3 rather than citing it.
- “A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives.” Rule 7: the no-headings rule for short requests is also stated in §8 of the main skill.

Verdict: contains patches

## Change 4

- Regression test observed red and green: the changed sentence covers a test run before and after a fix. Inputs: a parser regression test; a connection-pool regression test.
- Failure symptom: the moved sentence checks that the red run fails for the defect. Inputs: a test failing with the original exception; a test failing because a symbol does not compile.
- Unobserved red run: the changed sentence distinguishes a claim from an observed failure. Inputs: a regression test added after a parser fix; a regression test added after a timeout fix.
- Pull request disclosure and requested evidence: the new sentence delegates description content and identifies evidence when a reviewer asks. Inputs: a test-first commit; pasted failing output with a file and line.
- Failure-shape table: the changed cell identifies a regression test with no observed base-commit failure. Inputs: a new test for an incorrect result; a new test for a missing exception.
- Review checklist: the changed question checks whether a regression test was seen red. Inputs: a test for a crash fix; a test for a data-conversion fix.

Verdict: general change
