## Change 1: `adr-authoring`

- **"Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in Context as a fact, with its source. Where its source is a decision record, cite its rule by what it is about instead (One home)."**
  - Class: a rule that rests on a promise this record does not make.
  - Inputs: a record on JSON logging that relies on a logging library's documented guarantee to flush on exit; a service's record on token validation that relies on a platform team's record about mTLS between services.
  - This gives the Context instruction its missing boundary (rule 4).
- **Template, Context: "and no rule of this record or another is restated (One home)."**
  - Class: Context that restates a rule.
  - Inputs: a database-choice record whose Context paraphrases another record's retention rule; a record whose Context paraphrases its own R3.
  - It names One home where the writer fills in Context, so it is a citation, not a second copy.
- **"and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."**
  - Class: citing a rule in another repository.
  - Inputs: a service record citing the organization's platform record on egress; a library record citing a consuming application's record on the API version.
- **"Every record the text cites appears under Related ADRs, except a retired number that Context maps to its replacement (Record numbers), which has no file to link."**
  - Class: citations a reader cannot follow.
  - Inputs: a Justification citing `ADR-0031 R4` with no link; a Context citing a record from another repository.
  - The exception applies the existing Record numbers rule.
- **One home, rewritten: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."**
  - Class: one requirement written in two places.
  - Inputs: a Confirmation entry that repeats a rule's threshold; an older record without numbers cited from a new one.
- **"Where you cite a rule of another record, in any section, name what the rule is about, not what it decides…"**
  - Class: citations that drift from the rule they cite.
  - Inputs: a Justification that says "ADR-0031 R4 allows three retries"; a Negative consequence that quotes another record's timeout value.
- **"In the rule's own record, a section other than Rules and Context may say what the rule decides, with its number, as Negative, Open points, and Confirmation do."**
  - This gives the rule above its boundary.
  - Inputs: a Negative consequence that names the changed default of its own R2; an open point that asks for the value of its own R5.
- **"A table that summarizes rules holds rule numbers."**
  - Class: summary tables.
  - Inputs: a table that maps layers to rules; a table of migration phases.
- **Cite only what the reader needs (the whole bullet).**
  - Class: citations that change nothing a checker tests or an approver weighs.
  - Inputs: a token record with a "see also" to the logging record; a record on build tooling that reminds the reader that the dependency-pinning rule still applies.
  - Quiet input: a rule whose scope depends on another record's term.
  - The bullet carries its own boundary ("earns its place where removing it would change what a checker tests…").
- **"Where such a section refers to a requirement, it cites the rule that states it (One home), not the record."**
  - Class: references at the level of a whole record.
  - Inputs: Implementation notes that say "as ADR-0091 states"; a Confirmation entry that names a record but no rule.
- **No pointer rules: "a rule that only repeats a requirement of another rule… Leave it out; where an approver needs the link, give it in the Justification."**
  - Class: rules that add a number but no requirement.
  - Inputs: R7 that says "R3 also applies to batch jobs" with nothing more; a rule that copies another record's encryption rule.
- **Drafting checklist additions.**
  - These name existing rules so that the agent runs them. They are citations.
  - Inputs: a draft with a Justification that cites a neighboring record; a draft with a Context that paraphrases a rule.

Verdict: general change

## Change 2: `final-review`

- **"The request is a run of that fault on the new mechanism, with its duration and its output."** The change only removes "or a bound on the wait".
  - Class: replaced mechanisms.
  - Inputs: a Makefile target replaced by a script that polls a container; a `helm --wait` replaced by a `kubectl` polling loop.
- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: estimating how long a retry loop takes to fail.
  - Inputs: a loop of `curl` calls with no `--max-time`; a loop of database pings, each with a driver's default timeout.
  - Patch, by rule 7: `test-authoring` §3 ("A change that replaces a mechanism owes a run of its failures") already states this sentence word for word.
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Class and inputs as above.
  - Patch, by rule 7: it is copied verbatim from the same `test-authoring` §3 paragraph.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Patch, by rule 7: it restates `test-authoring` §3 ("Where the new one fails later than the old, it gets a deadline that bounds the whole wait, last attempt included, at the old one's time to fail; where it prints less, it prints what the old one printed").
  - `final-review` itself says that the rules its items check belong to `test-authoring`, and that findings cite those sections without restating them.

All three sentences are patches even though each has a class and two inputs. To fix them, keep the request sentence and replace the three copies with a citation of `test-authoring` §3. The next edit to that paragraph would otherwise update one copy and leave the other.

Verdict: contains patches

## Change 3: `problem-report-authoring`

### `SKILL.md`

- **§3 Goal: "State the goal where the step you got stuck on may not be the only way to it… A crash, a red build, a typo, or a broken page is its own goal…"**, the new test, and the Goal checklist item.
  - These give the goal rule its missing boundary (rule 4).
  - Inputs: a request for a flag to skip a build step, where the goal is faster CI; a question about a proxy setting, where the goal is reaching a private registry.
  - Quiet input: a segfault report.
- **§4 Ownership: "where more than one could", "Where the symptom sits in the project's own files… no isolation is owed", and the Ownership checklist item.**
  - Boundary.
  - Inputs: a crash seen through a framework and a database driver; a hosted-service failure seen through a CDN.
  - Quiet input: a dead link in the README.
- **"The nearest hit is the closest item the search returned, one with another symptom included: the sentence on the difference spares a triager the same search."**
  - Class: which search result the report names.
  - Inputs: a search that finds a closed issue about the same error with a different trigger; a search that finds an open issue in the same component with another symptom.
- **"Where the search found nothing, the report says so only in a slot the form or the genre has for what you searched… with no such slot, the query goes to the hand-over note."**, and the Duplicates checklist item.
  - Boundary.
  - Inputs: a GitHub form with a required "I searched for" field; a mailing-list report with no fields.
- **Count: "Where the count produced several reports, or a related report is known… A single report with no known relative says nothing about dependencies."**, and the Count checklist item.
  - Boundary.
  - Inputs: a client and server protocol mismatch filed as two reports; a single crash report.
- **Question 4: "Where the observation shows the expectation by itself… the observation is the grounding and needs no sentence of its own."** The example change ("nothing in the documentation promises this; it rests on our own setup") is only rewording.
  - Boundary.
  - Inputs: a segfault; a link that returns 404 on a docs page.
- **§6: "wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."**, and the Attribution checklist item.
  - Boundary.
  - Inputs: a report that mixes a user's recording with your own reproduction; a report that rests only on your own transcript.
- **"Where you changed or removed anything… and where nothing changed, say nothing."**, and the Redaction checklist item.
  - Boundary.
  - Inputs: a vendor ticket with substituted hostnames; a public report about a typo with nothing redacted.
- **Versions: "whose behavior the symptom could depend on… A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)."**, and the Reproducer checklist item.
  - Boundary.
  - Inputs: a rendering bug that depends on the browser version; a dead link in docs, where it does not.
- **§8: "a defect report opens with the core (§7)… the reproducer, where reproducing takes more than opening the place the report names or running the command it pastes; the workaround, where one exists; the analysis, marked, where you have one."**
  - Class: reports with no form, cut to the parts whose condition holds.
  - Inputs: a mailing-list report of a parser crash; a report about a wrong default in a project with no template.
- **"A report whose parts fit in a few sentences carries no headings: a misspelled name in a document is a title and two sentences (case 7)."**
  - Class: short reports.
  - Inputs: a typo in an error message; a broken anchor in a docs page.
- **§8: "what the expectation rests on, where the core does not show it (§5, question 4); the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)"**
  - Patch, by rule 7: it restates the conditions of §5 question 4 and of the version rule in §6 rather than citing them.
  - It has already drifted: §6 says "whose behavior the symptom could depend on", and §8 says "could depend on more than the project's files at the commit the report names". Those two conditions differ for a symptom that depends on a runtime but not on the project's version.
- **"…under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."**
  - Class: requests and questions with no form.
  - Inputs: a two-paragraph feature request; a question about intended behavior.
- **§11 intro: "An item applies only where the rule it asks about applies… skipped, not answered with 'none'."**, plus the sentence routing the answers for an issue you file to fix yourself to the hand-over note.
  - Class: checklists run on reports where an item does not apply.
  - Inputs: a typo report reviewed against Observation set; a vendor ticket reviewed against Workarounds.
- **The Form and Request checklist items.**
  - These name §8 and the slots of the request genre. They are citations.

### `references/colleague-message.md`

- **Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none."**
  - Patch, by rule 7: it restates the boundary that §3 now carries, with a narrower condition. §3 says "where a reader could know another way"; this row says "where you ask how to do something". The previous "Holds" already inherited §3's boundary.
- **Failing output row: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim."**
  - Class: chat messages backed by a CI link. It adapts §7's trim rule for this genre, which is what the table is for.
  - Inputs: a red `main` build with a link to the run; a failed deploy job with a link to its log.
- **Reproducer row: "The versions of your tools only where the failure could depend on them; a failure CI shows too does not."**
  - Class: versions in a chat message.
  - Inputs: a local build that fails only with one JDK; a test that fails on CI and locally.

### `references/project-conventions.md`

- **"the acceptance criterion, the slot a backlog item most often lacks"**
  - This deletes "the non-goals" and needs no class.
- **"ownership, duplicates, and disclosure need no line in it."**
  - Class: issues the reporter files to fix themselves.
  - Inputs: a bug a developer files before fixing it; a refactoring task filed in the team backlog.

### `references/request-genre.md`

- **"the duplicate search by finding whether someone asked before; what it found goes in the prior-proposals slot below."**
  - This is only rewording.
- **"Every request carries the first two. Each other slot appears only where its condition holds, and a two-paragraph request often needs none of them."**
  - Class: short requests.
  - Inputs: a request for one CLI option; a request for a new plugin API.
- **"A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."**
  - Patch, by rule 7: it restates the no-headings rule that the same change adds to §8 of `SKILL.md` ("one that fits in a few paragraphs carries no headings").
  - It also restates the negative-result rule, which §3 of `SKILL.md` and this file's own Alternatives slot already state.
- **Who else is blocked, Out of scope, and Alternatives, each with its condition.**
  - These give the slots their missing boundaries (rule 4).
  - Inputs: a request that adds a dependency; a request for a docs example.
- **Prior proposals: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."**
  - Patch, by rule 7: it restates the condition that §4 of `SKILL.md` now carries, rather than citing §4.
- **Grounding: "the grounding is then the task and what it costs today, stated as such, with who else has it where you know."**
  - Boundary.
  - Inputs: a request for a new export format; a request for a configuration hook.
- **Team backlog: "the acceptance criterion is the one a backlog item most often lacks."**
  - This deletes the non-goals clause and needs no class.

### `references/worked-cases.md`

- **The intro's rewording, and Case 7.**
  - Class: a report that is only its core.
  - Inputs: a misspelled variable on a configuration page; a wrong default value stated in a README.
- The same misspelled-name example now also appears in Question 4, the version rule, and §8. Rule 2 asks for examples from unrelated inputs, so at least two of those places should use a different kind of short report, such as a broken anchor or a wrong value in an error message.

Verdict: contains patches

## Change 4: `test-authoring`

- **"Check that the failure on the base commit names the bug's symptom, not a missing symbol."**
  - This sentence only moves and needs no class.
- **"A test nobody has seen red is a claim."**
  - Class: regression tests with no red run.
  - Inputs: a JUnit test for an off-by-one in a pagination helper; a pytest test for a parser that drops a trailing field.
- **"Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."**
  - Class: where the evidence of a red run lives.
  - Inputs: a Go fix whose new test is in the diff; a Jest fix where a reviewer asks for proof of the red run.
  - This resolves a conflict with `change-description-authoring` §2, Verification ("A new test that fails without the change is the default, and the default is not stated"), by deferring to that skill, as rule 7 asks.
- **§5 row: "No failing run on the base commit, by the author or by a test-first commit"**
  - Class: same as above.
  - Inputs: a fix with its test in the same commit and no run; a test-first commit series.
- **Checklist: "For a regression test: was it seen red on the base commit (§1)?"**
  - This cites §1.

The change missed one sentence that rule 7 requires it to reconcile in the same edit. In §3, the table row "A bug fix in a private helper" still says "the red run on the base commit is in the pull request". That now contradicts §1 and `change-description-authoring`.

Verdict: general change
