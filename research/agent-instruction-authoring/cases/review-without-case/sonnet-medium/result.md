## Change 1

- **Guarantee of a dependency, "Where a rule or a reason depends on the guarantee and its source is not a decision record … Where its source is a decision record, cite its rule by what it is about instead (One home)."**
  - Class: where a dependency's guarantee is recorded, by kind of source.
  - Inputs: a base image's README (Context fact with source), and a retry limit that ADR-0031 R4 states (cited by subject).
  - The second clause cites One home and restates none of its condition.
- **Context template, "no rule of this record or another is restated (One home)".**
  - Class: what Context may hold.
  - Inputs: a Context that copies a rule's threshold, and a Context that quotes a neighboring record's rule.
  - This is a citation.
- **Numbers freeze, cross-repository form `owner/repo ADR-NNNN Rn`, and "Every record the text cites appears under Related ADRs, except a retired number …".**
  - Class: how a citation is written and linked.
  - Inputs: a rule of another team's repository, and a retired number that Context maps.
  - Neither sentence repeats a rule stated elsewhere.
- **One home, rewritten ("in one rule", "by section and a short quote", "name what the rule is about, not what it decides", own-record exception).**
  - Class: every mention of a requirement outside its rule.
  - Inputs: a Consequences line citing another record's rule, and a Confirmation entry for the record's own rule.
  - The own-record exception gives the rule its missing boundary (rule 4), not a third exception.
- **Cite only what the reader needs.**
  - Class: citations in any section.
  - Inputs: a "see also" in Consequences (cut), and a Negative line citing the rule whose cost it states (kept).
  - It has both a firing case and a quiet case.
- **Every requirement is a rule, "it cites the rule that states it (One home), not the record".**
  - Class: references from Confirmation and Implementation notes.
  - Inputs: a Confirmation entry, and an Implementation note that refers to a requirement of another record.
  - This is a citation.
- **No pointer rules, "or only repeats a requirement of another rule … give it in the Justification".**
  - Class: rules that add a number and no requirement.
  - Inputs: "R5 applies to the export path", and "R6 restates R2's timeout".
  - It extends the existing rule's own class, with a stated place for the link.
- **Drafting, the added rule names and the second read of every sentence that cites a rule.**
  - Class: pre-publication check.
  - Inputs: a draft with a Justification full of rule numbers, and a draft with none.
  - These sentences name rules and restate none.

Verdict: general change

## Change 2

- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: how long a replacement mechanism waits on a fault.
  - Inputs: a deployment wait loop, and a client retry wrapper.
  - The class exists, but the sentence is word for word the rule in `test-authoring` §3, *A change that replaces a mechanism owes a run of its failures*, which is loaded with this skill.
  - The intro of `final-review` says "cite their sections in the findings; do not restate them here". It is a patch under rule 7.
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Same class, same verbatim copy of `test-authoring` §3, same rule 7.
  - It is a patch.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Same class, restated from `test-authoring` §3 ("it gets a deadline that bounds the whole wait, last attempt included … it prints what the old one printed").
  - It is a patch under rule 7.
  - Naming the section and keeping only the request wording would cite instead of restating.
- **Removal of the example list and of the loop arithmetic.**
  - Deleted text needs no class.

Patches (rule 7: restating a rule that another loaded instruction already states, where a citation is owed):

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."

Verdict: contains patches

## Change 3

Sentences with a class and two inputs, none a patch:

- **Goal, now limited to cases where another way may exist (SKILL.md §3 and its checklist item).**
  - Inputs: a report that an export fails, where another export route exists (fires), and a crash or a red build (quiet).
  - This is a boundary added under rule 4.
- **Ownership, "where more than one could … no isolation is owed" (§4 and its checklist item).**
  - Inputs: a typo in a README (quiet), and a failure seen through three layers (fires).
- **Nearest hit defined as the closest item returned, including another symptom.**
  - Inputs: a closed issue with a different symptom, and an open pull request.
- **No-result search recorded only in a slot, otherwise in the hand-over note (§4).**
  - Inputs: a form with a "searched for" field, and a bare mailing-list post.
- **Dependencies stated only when there are several reports or a known relative.**
  - Inputs: a split into client and server reports, and a lone report.
- **Q4, "the observation is the grounding".**
  - Inputs: a 404 link, and a changed default with no document.
- **Q4, new example "nothing in the documentation promises this; it rests on our own setup".**
  - It replaces an example, so it adds no rule.
- **§6, evidence label only where one kind could be mistaken for another.**
  - Inputs: a transcript that mixes the reporter's and a colleague's, and a report with only your own output.
- **§6, one sentence on changed names only where something changed.**
  - Inputs: a redacted token, and an untouched public reproducer.
- **§6, versions only of layers the symptom could depend on (and the matching checklist items).**
  - Inputs: a driver behind a proxy, and a wrong name in a docs page.
- **§8, no-form order made conditional.**
  - Inputs: a crash with a complex stack, and a one-line docs typo.
- **§11 intro, items skipped when their condition fails.**
  - Inputs: a colleague message, and a vendor ticket.
- **Colleague-message table, the Failing-output and Reproducer rows.**
  - Inputs: a message with a CI run link, and a screen-only symptom.
- **Colleague-message Goal row.**
  - It holds on its own genre inputs (a failing test versus a how-to question).
  - It does repeat the §3 condition, but it states how the rule applies to this genre, which is what the table is for.
- **project-conventions, non-goals removed and "need no line in it".**
  - These follow the changes above.
- **worked-cases Case 7 and its framing sentences.**
  - Inputs: a docs typo, and a wrong flag name in a help text.
  - It illustrates §8 and follows the pattern of the other worked cases.
- **request-genre, "Every request carries the first two. Each other slot appears only where its condition holds …" and the reconditioned slots.**
  - Inputs: a two-paragraph request (quiet), and a request that adds a dependency (fires).

Patches:

- request-genre, "so a setting that does not serve you is stated beside the problem and not again under alternatives".
  - The same file's Alternatives slot already says a setting that does not solve the problem is a negative result placed with the problem, "as §3 of the skill says".
  - This is a restatement (rule 7).
  - It is also a single-case example, a setting tried and filed twice. It adds no second class, so it fails rule 9's test.
- request-genre, "a request that fits in a few paragraphs carries no headings".
  - SKILL.md §8 now says the same for requests and questions, "one that fits in a few paragraphs carries no headings".
  - Rule 7 asks for a citation, not a second copy of the condition.
- request-genre, "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says".
  - This restates §4's condition. The earlier text only pointed at §4.
  - Rule 7 asks for a pointer to §4.

Verdict: contains patches

## Change 4

- **Red on the base commit, "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide".**
  - Class: which skill owns what a description says about verification.
  - Inputs: a parser bug fix, and a fix to a retry loop.
  - It names the other instruction, as rule 7 asks. It also removes the contradiction with that skill's rule that a failing-without-the-change test "is the default, and the default is not stated" (rule 3).
- **"A test nobody has seen red is a claim … where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line."**
  - Class: what counts as evidence of a red run when someone asks.
  - Inputs: a Java regression test, and a pytest regression test.
  - This is a reworded sentence, not a new rule.
- **§5 table row, "No failing run on the base commit, by the author or by a test-first commit".**
  - Class: how a never-red test shows.
  - Inputs: a test added after the fix with no first commit, and a test whose fix and test land in one commit.
  - It drops the pull-request wording to match the oracle above.
- **§11 checklist item, "was it seen red on the base commit (§1)?"**
  - The checklist names the rule, which is a citation.

Verdict: general change
