## Change 1

- Dependency guarantees from a non-record source: class, facts needed to support a rule or reason; inputs, a base-image entrypoint guarantee and a library’s documented retry behavior.
- Dependency guarantees sourced from a decision record: class, citations to another record’s decision; inputs, a record about certificate trust and one about message delivery.
- The Context template’s prohibition on restating rules: class, placement of requirements and decisions in an ADR; inputs, a record about token validation and one about database selection. This names **One home** in the template.
- Cross-repository rule citations and the **Related ADRs** exception: class, identifying cited records; inputs, a rule in a neighboring repository and a retired number mapped to its replacement.
- **One home**, including the citation form, cross-record wording, rationale, same-record sections, and summary tables: class, keeping a requirement in one authoritative rule; inputs, a retry limit cited by another ADR and a timeout rule summarized in its own ADR.
- **Cite only what the reader needs**, including unnecessary citations, the force of uncited rules, and rewriting unclear rules: class, deciding whether a citation affects review; inputs, a security requirement that depends on another rule and an availability rule that merely shares a subject with another record.
- The changed **Every requirement is a rule** sentence: class, references to requirements outside **Rules**; inputs, a Confirmation entry and an Implementation note. It repeats **One home**.
- **No pointer rules**, including the instruction to leave them out and put a needed link in the Justification: class, rules that add no independent requirement; inputs, a rule repeating another record’s retry limit and a rule saying another record applies.
- The publication checks over rules and citing sentences: class, checking related ADRs before publication; inputs, a new interface ADR citing a security rule and a revised deployment ADR citing an availability rule.

Patch:

> “Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record.”

Rule 7 makes this a patch: it restates the citation rule already stated under **One home**, including its condition, rather than citing it without restatement.

Verdict: contains patches

## Change 2

- The changed opening sentence about a replaced mechanism: class, comparing failure behavior of a replacement; inputs, a replaced deployment step and a replaced client.
- Counting each attempt at its own timeout, including an unbounded call: class, failure duration of a replacement loop; inputs, a network poll with a default timeout and a build retry whose command has no timeout.
- Counting the overrun of a deadline checked before an attempt: class, deadlines around retry loops; inputs, a service readiness poll and an artifact-download retry.
- The finding for a replacement that fails later or prints less: class, regressions in failure behavior; inputs, a quieter deployment failure and a slower client timeout.
- The request for a run with duration and output: class, evidence for failure behavior; inputs, a failed image pull and an unresponsive peer.
- The request for a deadline or restored output: class, remedies for a slower or quieter replacement; inputs, a wait loop that exceeds the old failure time and a build target that omits an old diagnostic.

Patches:

> “On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning.”

> “Count a deadline checked before each attempt as overrun by up to one attempt and one sleep.”

> “For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output.”

Rule 7 makes these patches: `test-authoring` §3 already states these conditions and remedies. `final-review` identifies that skill as the owner of test rules, so these copies should cite it rather than restate it.

Verdict: contains patches

## Change 3

- Goal rule, rationale, examples, and test: class, reports where the blocked step may have another route to the user’s goal; inputs, a request about configuring retries and a colleague message about deploying a service.
- Ownership rule and direct-evidence boundary: class, deciding whether isolation between projects is needed; inputs, a typo in a project’s own README and a failure passing through a client and server.
- Nearest search hit: class, reporting the closest result even when its symptom differs; inputs, a tracker search for a crash and a search for a missing API capability.
- Null search result: class, placing a search query when no result is found; inputs, a form with a search field and a mailing-list report with no such field.
- Dependency statements for reports: class, identifying relationships between reported problems; inputs, linked client and server reports and a single unrelated documentation defect.
- Observation as grounding: class, expectations evident from the observation; inputs, a crash and a broken link.
- Weak-grounding example: class, stating the basis of an unsupported expectation; inputs, reliance on undocumented configuration behavior and reliance on another product’s output.
- Evidence labels: class, distinguishing sources of evidence when attribution could be confused; inputs, the author’s pasted output and a reporter’s log.
- Redaction notice: class, telling readers what kinds of material were changed; inputs, a public report with substituted private names and an internal report with no redactions.
- Version scope and its README example: class, versions that can affect a symptom; inputs, a misspelled configuration name and a browser-dependent rendering failure.
- No-form structure, conditional parts, headings, and genre slots: class, composing reports without a prescribed form; inputs, a short documentation typo and a defect with a reproducer and workaround.
- Checklist applicability, answers, and backlog handling: class, applying review checks only where their rules apply; inputs, a self-assigned issue and a vendor support ticket.
- Changed checklist questions on goal, ownership, duplicates, count, grounding, attribution, reproducer, redaction, form, and request: class, checking the corresponding boundaries above; inputs, a short typo report and a multi-project failure report. These are checklist citations of the rules.
- Colleague-message goal, trimmed output, and tool-version entries: class, shortening a message to someone who shares context; inputs, a linked CI failure and a locally reproduced command failure.
- Project-conventions sentences on acceptance criteria and self-assigned issues: class, the reduced form of a team backlog item; inputs, a self-assigned bug and a team feature request.
- Request-genre search sentence, conditional slots, problem and acceptance criterion, blocked parties, scope, prior proposals, alternatives, grounding, and backlog sentence: class, information a request needs under its circumstances; inputs, a small request with no known alternative and a costly API request with a prior proposal.
- Worked-case introduction and case 7, including its sample report and hand-over sentence: class, illustrating a report whose observation supplies its grounding and whose other slots do not apply; inputs, a misspelled environment variable and a wrong command name in a documentation page.

Verdict: general change

## Change 4

- “A regression test is observed failing on the code before the fix and passing after it.” Class: evidence that a regression test detects a fix. Inputs: a parser regression and a connection-pool regression.
- “Check that the failure on the base commit names the bug's symptom, not a missing symbol.” Class: distinguishing a meaningful red run from a setup or compilation failure. Inputs: a test failing on a wrong return value and one failing on a missing method.
- “A test nobody has seen red is a claim.” Class: unverified regression-test effectiveness. Inputs: a test for an exception and a test for an incorrect persisted value.
- The sentence assigning PR wording to `change-description-authoring` and specifying evidence when requested: class, ownership of verification text and evidence for a reviewer; inputs, a PR whose CI already shows the test and a review that asks for failing output.
- The changed regression-test table entry: class, detecting a test never observed failing on the base; inputs, a test-first commit and a test added after a fix.
- The changed checklist question: class, checking whether a regression test was seen red; inputs, a timeout fix and a serialization fix.

Verdict: general change
