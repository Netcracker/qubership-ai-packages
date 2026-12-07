## Change 1

Every added or changed sentence below has a class and two inputs that differ from each other.

- **Guarantee of a dependency, split by source.**
  - Class: where to record a guarantee that a rule depends on.
  - Inputs: a base image's README, which goes into Context as a fact with its source; and a guarantee that another ADR's rule states, which is cited by what it is about.
  - The citation to **One home** is a pointer, not a restatement.
- **Context placeholder: "no rule of this record or another is restated (One home)".**
  - Class: what Context may contain.
  - Inputs: a Context that paraphrases a retry limit; and a Context that copies the conditions of a sibling record's rule.
- **Numbers freeze: cross-repository citation form `owner/repo ADR-NNNN Rn`.**
  - Class: citing a rule that lives in another repository.
  - Inputs: an ADR in a shared platform repository; and an ADR in a sibling service repository.
- **"Every record the text cites appears under Related ADRs, except a retired number …".**
  - Class: completeness of the link list.
  - Inputs: a citation in a Justification; and a citation in a Consequences entry.
  - The exception cites **Record numbers**.
- **One home, rewritten.**
  - Class: where and how a requirement is cited.
  - Inputs: a record with numbered rules; and a record without numbers, which cites by section and quote.
  - The "what it is about, not what it decides" clause has the inputs ADR-0031 R4 and a rule of an unrelated record.
  - The Negative, Open points, and Confirmation allowance has the inputs a Negative entry and a Confirmation entry.
- **Cite only what the reader needs.**
  - Class: citations that show familiarity and change no verdict.
  - Inputs: a "see also" in Context; and a "rule that shares a subject" in a Consequences entry.
  - The sentence also gives the fix: rewrite the citing rule.
- **Every requirement is a rule, reworded.**
  - Class: how Confirmation and Implementation notes refer to a requirement.
  - Inputs: a Confirmation entry; and an Implementation note.
- **No pointer rules, extended to a rule that only repeats another rule.**
  - Class: rules that add a number and no requirement.
  - Inputs: an R5 that repeats an R2 under another topic; and a rule that copies a superseded record's rule.
  - It points at the Justification for the link, so it is not a bare restatement of **One home**.
- **Drafting checklist: the added rule names, and the pass over sentences outside Rules.**
  - Class: pre-publication review.
  - Inputs: a Context sentence; and a Justification sentence.
  - Naming a rule so that it gets run is a citation under rule 7.

Verdict: general change

## Change 2

The class of the changed paragraph is the item "replacement of a mechanism". Its two inputs are a build target replaced by a script, and a polling wait replaced by a client. The class is fine. The added sentences are the problem.

`test-authoring` §3, "A change that replaces a mechanism owes a run of its failures", is loaded with `final-review` and carries the same text word for word. `final-review` also says of its own items: "cite their sections in the findings; do not restate them here". These sentences are patches:

- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."

Rule 7 makes all three patches. Each restates a rule that another instruction the reviewer got already states, where rule 7 asks for a citation naming that instruction. The next edit to `test-authoring` §3 will leave two copies that disagree.

The deleted examples and the deleted loop formula need no class. The unchanged sentence "A replacement that fails later or prints less … is a finding" is not part of the diff.

Verdict: contains patches

## Change 3

These sentences have a class and two inputs:

- **Goal rule and its checklist item.**
  - Class: when to state the task.
  - Inputs: stuck on a CLI step where another route exists, which is owed; and a typo or red build, which is exempt.
- **Ownership isolation, "where more than one could … no isolation is owed".**
  - Class: defects located in the project's own artifact.
  - Inputs: a dead link in a docs page; and a crash whose trace stops in the project's code.
- **Nearest-hit definition.**
  - Class: what counts as the nearest hit.
  - Inputs: a closed will-not-fix report; and an open report with another symptom.
- **Null search result goes only in a slot, otherwise to the hand-over note.**
  - Class: reporting an empty search.
  - Inputs: a form with a "searched" field; and a mailing-list post.
- **Dependencies stated only where there are several reports or a known relative.**
  - Class: when to state dependencies.
  - Inputs: a split by owner; and a single standalone report.
- **Q4 "the observation is the grounding".**
  - Class: expectations that the observation shows by itself.
  - Inputs: a crash; and a 404 link.
- **Changed weak-grounding example ("nothing in the documentation promises this …").**
  - Class: saying what a weak grounding rests on.
  - Inputs: a personal setup; and another product's behavior.
- **§6 source label only "wherever a reader could take one for another".**
  - Class: attribution.
  - Inputs: a reporter's log mixed with your own run; and a report that has only your own output.
- **Redaction sentence "where nothing changed, say nothing".**
  - Class: the change notice.
  - Inputs: a report with substituted hostnames; and one with nothing redacted.
- **Version rule limited to layers whose version could change the outcome, and its checklist wording.**
  - Class: which layers need a version.
  - Inputs: a runtime-dependent crash; and a static-document defect.
  - The README sentence in this rule is the one example for it.
- **§8 no-form order, each part only where its condition holds.**
  - Class: sections of a report with no form.
  - Inputs: a library crash with a reproducer; and a one-line doc fix.
- **§11 intro, "an item applies only where the rule it asks about applies".** Class: reading the checklist. Inputs: a colleague message; and a vendor ticket.
- **Remaining checklist item conditions and the self-filed-issue wording.**
  - Class: item scope.
  - Inputs: a team-backlog item; and an issue you file to fix yourself.
- **`project-conventions` edits.**
  - Class: backlog items.
  - Inputs: a request in a backlog; and a self-filed bug.
- **Colleague table, "say nothing about the trim".**
  - Class: pasting a trimmed log in chat.
  - Inputs: a CI run link; and a log in a gist.
  - The table is the place for genre exceptions to §7.
- **`request-genre` conditional slots (who is blocked, scope, prior proposals, alternatives) and the grounding sentence.**
  - Class: slots owed only where their condition holds.
  - Inputs: a request that adds a dependency; and a request for a doc fix.

Patches:

- "Each other slot appears only where its condition holds, and a two-paragraph request often needs none of them. A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives." (`request-genre.md`)
  - Rule 7 makes it a patch. "A slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings" is added in the same change to `SKILL.md` §8, and it covers requests.
  - "Each fact appears once" restates §7 ("each section carries at least one fact absent from every earlier one") and §9.
  - The setting clause restates §3 (a failed setting is a negative result and sits beside the symptom). The same file already says this in its Alternatives bullet.
  - The setting example also repeats the input of worked case 3, so it fits one input, not a class. Rule 6 applies to that part.

The other sentences hold up, so this is the only patch. Fix it by deleting the sentence and keeping the pointer to §8.

Verdict: contains patches

## Change 4

- **§1 Red on the base commit, rewritten.**
  - Class: what `test-authoring` requires of a regression test, and who decides what the pull request says.
  - Inputs: a bug fix in a parser; and a fix in a pricing rule.
  - "A test nobody has seen red is a claim" restates the removed sentence in the same section, so it duplicates nothing.
  - The delegation names `change-description-authoring`, as rule 7 wants.
  - Its Verification slot ("a new test that fails without the change is the default, and the default is not stated") agrees with the delegation.
  - The reviewer-request clause is moved text.
- **§5 row "A regression test never seen red".**
  - Class: how this shape shows in the diff.
  - Inputs: a fix commit with no test-first commit; and a fix with no recorded failing run.
- **Checklist item "was it seen red on the base commit (§1)?".**
  - Class: review question.
  - Inputs: a regression test for a crash; and one for a wrong total.

One thing sits outside the diff. The first row of the §3 table still says "the red run on the base commit is in the pull request". That reads against the new delegation, and the author should fix it in a follow-up. It does not make any changed sentence a patch.

Verdict: general change
