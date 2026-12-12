## Change 1

- **Guarantee of a dependency**: "Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base image's README, state the guarantee in **Context** as a fact, with its source."
  - Class: a fact the record relies on whose source has no rule numbers.
  - Input 1: a record about TLS that relies on a base image's documented trust-store entrypoint.
  - Input 2: a record about retries that relies on an HTTP library's documented idempotency handling.
  - Result: general. It narrows an existing rule.
- **Guarantee of a dependency**: "Where its source is a decision record, cite its rule by what it is about instead (**One home**)."
  - Class: a guarantee that another record decides.
  - Input 1: a service record that relies on a platform record's rule requiring mTLS between pods.
  - Input 2: an API record that relies on an organization record's rule on token lifetime.
  - Result: general. It cites **One home** and does not restate it.
- **Context template**: "no rule of this record or another is restated (**One home**)."
  - Class: Context sections that repeat rules.
  - Input 1: a record whose Context paraphrases its own R3.
  - Input 2: a record whose Context quotes a rule from a neighboring record.
  - Result: general. This is a citation.
- **Numbers freeze**: "and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."
  - Class: citing a rule across repositories.
  - Input 1: a service record that cites a platform repository's network record.
  - Input 2: a library record that cites an organization-wide security record.
  - Result: general.
- **Numbers freeze**: "Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no file to link."
  - Class: cited records without a link.
  - Input 1: a Justification that cites ADR-0031 R4 without a Related ADRs entry.
  - Input 2: a superseding record that maps a retired number in its Context. This is the quiet input.
  - Result: general. The exception is the rule's boundary.
- **One home**: "a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short quote where the record has no numbers)."
  - Class: restated requirements.
  - Input 1: a Confirmation entry that paraphrases R2.
  - Input 2: a record without numbers that cites an older record's Decision section.
  - Result: general.
- **One home**: "Where you cite a rule of another record, in any section, name what the rule is about, not what it decides …"
  - Class: cross-record citations that carry the cited value.
  - Input 1: "ADR-0031 R4 allows three retries" in a Justification.
  - Input 2: "the key rotation period of ADR-0040 R2" in a Negative entry.
  - Result: general.
- **One home**: "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number …"
  - Class: sections inside the rule's own record.
  - Input 1: a Negative entry that names the changed default of R5.
  - Input 2: an Open point that names the timeout R3 leaves open.
  - Result: general. This is the boundary of the preceding sentence.
- **One home**: "A restatement drifts." and "A table that summarizes rules holds rule numbers."
  - These are reworded and need no check.
- **Cite only what the reader needs**: all five sentences.
  - Class: citations that change neither a check nor an approver's reasoning.
  - Input 1: a token record whose rule ends "see also ADR-0012". The rule fires and the citation goes.
  - Input 2: a precedence rule that has to name the rule it overrides. The rule stays quiet and the citation stays.
  - Result: general. It overlaps **No pointer rules** only in subject: that rule covers a whole rule, and this one covers a citation inside a sentence.
- **Every requirement is a rule**: "Where such a section refers to a requirement, it cites the rule that states it (**One home**), not the record."
  - Class: references to a whole record.
  - Input 1: an Implementation note that says "as ADR-0091 states".
  - Input 2: a Confirmation entry that says "per the auth record".
  - Result: general.
- **No pointer rules**: "a rule that only repeats a requirement of another rule, or only says that another rule applies … Leave it out; where an approver needs the link, give it in the Justification."
  - Class: rules that add a number and no requirement.
  - Input 1: an R9 that repeats R2's limit.
  - Input 2: an R7 that says "ADR-0031 R4 applies".
  - Result: general. **One home** says where a requirement lives; this rule says what to do with the duplicate.
- **Drafting from the user's input**: the review list gains **No pointer rules** and **Cite only what the reader needs**, plus the pass over citing sentences outside **Rules**.
  - Class: a pre-publish check of citations in every section.
  - Input 1: a Justification that cites a neighboring record.
  - Input 2: a Consequences entry that restates another record's rule.
  - Result: general. These are citations.

Verdict: general change

## Change 2

- **"the one the old mechanism met most often, which its error handling or the CI history shows"**
  - The change only deletes the parenthetical examples, so this needs no class.
- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: the worst-case wait of a retry loop.
  - Input 1: a `helm --wait` replaced by a `kubectl wait` loop.
  - Input 2: a single HTTP call replaced by a client that retries.
  - Result: patch. It copies `test-authoring` §3, "A change that replaces a mechanism owes a run of its failures", word for word, apart from "On the second fault".
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Same class and inputs.
  - Result: patch. It is the same copy of `test-authoring` §3.
- **"The request is a run of that fault on the new mechanism, with its duration and its output."**
  - Class: what a finding asks for.
  - Input 1: a replaced build target.
  - Input 2: a replaced deployment step.
  - Result: general.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Same class.
  - Result: patch. It restates `test-authoring` §3, "Where the new one fails later than the old, it gets a deadline … where it prints less, it prints what the old one printed".

Verdict: contains patches

Patch sentences:

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." This breaks rule 7.
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." This breaks rule 7.
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." This breaks rule 7.

Each one restates a rule that `test-authoring` §3, a skill loaded with this one, already states. `final-review`'s own opening says: "cite their sections in the findings; do not restate them here." The next edit to either copy will make the two disagree. The fix is to cite `test-authoring` §3 in place of the three sentences.

## Change 3

**`SKILL.md`**

- **§3 Goal**: the new heading, "A maintainer who knows another way …", "A crash, a red build, a typo, or a broken page is its own goal …", and the conditional *Test*.
  - Class: reports where the reporter's step may not be the only way to the task.
  - Input 1: a question about limiting retries by elapsed time when a timeout option exists. The rule fires.
  - Input 2: a request for a CSV export where an API already returns the data. The rule fires.
  - Quiet input: a segfault on startup.
  - Result: general. It gives the rule its missing boundary (rule 4).
- **§4 Ownership**: "where more than one could" and "Where the symptom sits in the project's own files … no isolation is owed."
  - Class: defects whose location already names the owner.
  - Input 1: a dead link in the project's docs. This is the quiet input.
  - Input 2: a TLS failure seen through an HTTP library and a proxy. The rule fires.
  - Result: general.
- **§4 Duplicates**: "The nearest hit is the closest item the search returned, one with another symptom included …"
  - Class: search results that are related but not identical.
  - Input 1: an open issue on the same API that reports a different exception.
  - Input 2: a closed issue with the same error string.
  - Result: general.
- **§4 Duplicates**: "Where the search found nothing, the report says so only in a slot …; with no such slot, the query goes to the hand-over note."
  - Class: searches that return nothing.
  - Input 1: a GitHub form with a "what I searched" field.
  - Input 2: a mailing list post, which has no such slot.
  - Result: general.
- **§4 Count**: "Where the count produced several reports, or a related report is known, …" and "A single report with no known relative says nothing about dependencies."
  - Input 1: a protocol change split into a client report and a server report.
  - Input 2: a single typo report. This is the quiet input.
  - Result: general. This is a boundary.
- **§5 question 4**: "Where the observation shows the expectation by itself … needs no sentence of its own."
  - Input 1: a link that returns 404 in a README. This is the quiet input.
  - Input 2: a changed default timeout, which still needs a grounding sentence.
  - Result: general.
- **§5 question 4**: the reworded example of weak grounding.
  - This changes only the example and needs no check.
- **§6 Every claim carries its source**: "wherever a reader could take one for another; a report whose evidence is all your own pasted output needs no label."
  - Input 1: a report that mixes the reporter's log with your own transcript. The rule fires.
  - Input 2: a report that holds only your own transcript. This is the quiet input.
  - Result: general.
- **§6 Redaction**: "Where you changed or removed anything, … and where nothing changed, say nothing."
  - Input 1: a public report with a substituted hostname.
  - Input 2: a report that carries no private data.
  - Result: general.
- **§6 Versions**: the new heading, the README example, and the *Test*.
  - Class: layers whose version cannot change the outcome.
  - Input 1: a failure in a Kubernetes operator, which needs the cluster and chart versions.
  - Input 2: a misspelled name in a README. This is the quiet input.
  - Result: general.
- **§8**: "Where there is no form and no guide, a defect report opens with the core (§7) …"
  - Result: general.
- **§8**: "what the expectation rests on, where the core does not show it (§5, question 4)"
  - Result: patch. It restates the boundary of question 4 in other words.
- **§8**: "the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)"
  - Result: patch. It restates §6's condition, and the wording has already drifted from "whose behavior the symptom could depend on".
- **§8**: "the reproducer, where reproducing takes more than opening the place the report names or running the command it pastes"
  - Input 1: a docs typo.
  - Input 2: a CLI one-liner whose pasted output already reproduces it.
  - Result: general.
- **§8**: "A report whose parts fit in a few sentences carries no headings …"
  - Input 1: a dead link.
  - Input 2: a wrong default in help text.
  - Result: general.
- **§8**: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings."
  - Result: patch. It restates the new opening paragraph of `references/request-genre.md` "The slots". It also applies conditions to the slots of a question, which have none.
- **§11 opening**: "An item applies only where the rule it asks about applies …" and the sentences on how and where answers go.
  - Input 1: Count on a single report.
  - Input 2: Redaction on a report where nothing changed.
  - Result: general.
- **§11 opening**: "its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue."
  - Result: patch. It restates the changed sentence in `references/project-conventions.md` ("need no line in it"), so the rule now lives in two files.
- **§11 items**: Goal, Ownership, Duplicates, Count, Grounding, Attribution, Reproducer, Redaction, Form, and Request.
  - Result: general. Under rule 7, naming a rule in a checklist is a citation.

**`references/colleague-message.md`**

- **Goal row**: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none"
  - Result: patch. It restates §3's new boundary and has already drifted, because "where you ask how to do something" is narrower than §3. "Holds" was enough once §3 carries its own boundary.
- **Failing output row**: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim"
  - Class: chat messages backed by a CI link.
  - Input 1: a red build with its run link.
  - Input 2: a failed deploy job with its log link.
  - Result: general. It changes the shape of §7's trim rule for this genre, which is what the table is for.
- **Reproducer row**: "The versions of your tools only where the failure could depend on them"
  - Result: patch. It restates §6's condition.
- **Reproducer row**: "; a failure CI shows too does not"
  - Result: general. This is specific to the genre.

**`references/project-conventions.md`**

- **"for a request, the acceptance criterion, the slot a backlog item most often lacks"** and **"ownership, duplicates, and disclosure need no line in it"**
  - Input 1: a backlog request for a report export.
  - Input 2: an issue filed to fix a flaky test yourself.
  - Result: general.

**`references/request-genre.md`**

- **"what it found goes in the prior-proposals slot below."**
  - Result: general.
- **Slots opening**: "Every request carries the first two. Each other slot appears only where its condition holds …" and "A slot is what the request says, not a heading …"
  - Input 1: a two-paragraph request for a CLI flag alias.
  - Input 2: a request for a new dependency, which needs most slots.
  - Result: general.
- **Slots opening**: "so a setting that does not serve you is stated beside the problem and not again under alternatives"
  - Result: patch. It restates the negative-result rule in §3 and in the "One kind moves" sentence of the Alternatives bullet.
- **Who else is blocked**: the new heading and its two sentences.
  - Input 1: a request for a new dependency.
  - Input 2: a request for an alias.
  - Result: general.
- **What is out of scope**: the new heading and its sentence.
  - Result: general.
- **Prior proposals**: the heading, and "A link to the prior discussion and the difference in one sentence."
  - Result: general.
- **Prior proposals**: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says."
  - Result: patch. It restates §4's rule on null searches.
- **Alternatives**: the new heading and its singular rewording.
  - Result: general.
- **Alternatives**: "… in a sentence that says it does not fix it, as §3 of the skill says."
  - Result: patch. It restates §3 and has already drifted, because §3 still allows a heading, and worked case 3 uses one.
- **Grounding**: "the grounding is then the task and what it costs today, …"
  - Result: general.
- **Request in a team's own backlog**: the backlog sentence.
  - Result: general.

**`references/worked-cases.md`**

- **The opening sentences and case 7**
  - Class: a report that is only its core.
  - Result: general.
  - Side note, not a rule 9 patch: the misspelled-name example now appears in §5, §6, §8, and case 7. Rule 2 asks for examples from different domains.

Verdict: contains patches

Patch sentences:

1. §8: "what the expectation rests on, where the core does not show it (§5, question 4)". This breaks rule 7.
2. §8: "the version of every layer, where the symptom could depend on more than the project's files at the commit the report names (§6)". This breaks rule 7.
3. §8: "A request and a question take the slots their references name, in that order, under the same rule: a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings." This breaks rule 7.
4. §11: "its Ownership, Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the issue." This breaks rule 7.
5. `colleague-message.md`, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". This breaks rule 7.
6. `colleague-message.md`, Reproducer row: "The versions of your tools only where the failure could depend on them". This breaks rule 7.
7. `request-genre.md`: "so a setting that does not serve you is stated beside the problem and not again under alternatives". This breaks rule 7.
8. `request-genre.md`: "otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says." This breaks rule 7.
9. `request-genre.md`: "in a sentence that says it does not fix it, as §3 of the skill says." This breaks rule 7.

Each one restates the condition of a rule that another section or file of the skill already states. Numbers 2, 5, and 9 have already drifted from their source.

## Change 4

- **§1 Red on the base commit**: "A regression test is observed failing on the code before the fix and passing after it."
  - Result: general. Only the clause that tied the evidence to the pull request is removed.
- **§1**: "Check that the failure on the base commit names the bug's symptom, not a missing symbol."
  - Result: general. The sentence only moves.
- **§1**: "A test nobody has seen red is a claim."
  - Class: regression tests nobody has observed failing.
  - Input 1: a fix in a JDBC driver's parser.
  - Input 2: a fix to a CLI flag's validation.
  - Result: general.
- **§1**: "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."
  - Class: where the evidence of a red run lives.
  - Input 1: a pull request whose description stays quiet on the default red run, as `change-description-authoring` §2 Verification asks.
  - Input 2: a review in which the reviewer asks for the failing output.
  - Result: general. It hands the question to the skill that owns it and does not restate that skill's rule.
- **§5 row**: "No failing run on the base commit, by the author or by a test-first commit"
  - Input 1: a regression test added in the same commit as the fix, with no run on the base commit.
  - Input 2: a test-first commit series.
  - Result: general.
- **§11**: "For a regression test: was it seen red on the base commit (§1)?"
  - Result: general. This is a citation.

Side note, not a patch: the §3 table row "A bug fix in a private helper" still says "the red run on the base commit is in the pull request". That contradicts the new §1, and rule 7 asks for it to be fixed in the same edit.

Verdict: general change
