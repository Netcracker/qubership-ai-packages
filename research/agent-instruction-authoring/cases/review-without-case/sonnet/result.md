## Change 1

| Sentence | Class | Two inputs |
| --- | --- | --- |
| Guarantee of a dependency: "Where a rule or a reason depends on the guarantee and its source is not a decision record… state the guarantee in **Context** as a fact… Where its source is a decision record, cite its rule by what it is about instead (**One home**)." | Where a guarantee is recorded, by kind of source | A base image's README; a rule of another ADR |
| Context placeholder: "no rule of this record or another is restated (**One home**)" | Context sections that restate rules | Context copying a retry limit from another ADR; Context repeating this record's own rule |
| Numbers freeze: `owner/repo ADR-NNNN Rn`, and "Every record the text cites appears under **Related ADRs**, except a retired number…" | Citations that leave the record | A rule of an ADR in another repository; a retired number that Context maps |
| One home: "stated once, in one rule… cite it by number (by section and a short quote where the record has no numbers)" | Citing a rule | A numbered record; an unnumbered legacy record |
| One home: "name what the rule is about, not what it decides" | Citing another record's rule | A Justification sentence; a Consequences sentence |
| One home: "In the rule's own record, a section other than **Rules** and Context may say what the rule decides, with its number" | Citing a rule inside its own record | Negative; Confirmation |
| **Cite only what the reader needs** | Citations in any section | A "see also" in the Justification; a "this rule still applies" reminder in a rule |
| **Every requirement is a rule**: "cites the rule that states it, not the record" | Sections outside Rules that refer to a requirement | Confirmation; Implementation notes |
| **No pointer rules**: "only repeats a requirement of another rule… Leave it out; where an approver needs the link, give it in the Justification" | Rules that add a number and no requirement | A rule restating another rule in the same topic; a rule restating one under another layer tag |
| Pre-publish check: "read every sentence outside **Rules** that cites a rule… against **One home** and **Cite only what the reader needs**" | Reviewing citations before publishing | A Context sentence; a Consequences sentence |

Each sentence has its class and two inputs. None restates a rule, and none is a third exception. Where Context and One home meet, the Context placeholder only cites One home.

Verdict: general change

## Change 2

| Sentence | Class | Result |
| --- | --- | --- |
| The old examples and the loop formula are deleted. | Deletion | Needs no class. |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | How to count a loop's longest wait | Has a class and two inputs (a retry loop, a deploy wait). It is a patch under rule 7: it repeats, nearly word for word, the paragraph "A change that replaces a mechanism owes a run of its failures" in `test-authoring` §3. |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | Same | Patch under rule 7, copied from `test-authoring` §3. |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | What to request for a slower or quieter replacement | Patch under rule 7. `test-authoring` §3 already says: "it gets a deadline that bounds the whole wait, last attempt included, at the old one's time to fail; where it prints less, it prints what the old one printed". |

The skill's own text says "cite their sections in the findings; do not restate them here". The loaded skill already owns these conditions. Rule 7 asks the item to cite `test-authoring` §3 by name. Copying the conditions into `final-review` means the two will drift.

Verdict: contains patches

## Change 3

`SKILL.md`:

| Sentence | Class | Two inputs |
| --- | --- | --- |
| Goal rule: "where the step you got stuck on may not be the only way to it… A crash, a red build, a typo, or a broken page is its own goal" | Whether a report needs a goal sentence | "How do I do X" in a chat; a failing build |
| Ownership: "where more than one could… the place the report names is the evidence, and no isolation is owed" | Isolation for defects in the project's own files | A dead link in docs; a crash whose trace stops in the project |
| Duplicates: definition of "nearest hit" | Which hit to cite | A hit with another symptom; a closed will-not-fix item |
| Search that found nothing: say so only in a slot the form has, else the hand-over note | Where a null result goes | A form with a "searched" field; a mailing list |
| Count: dependencies stated only where there are several reports or a known relative | Dependency statements | A single report; a pair of linked reports |
| Question 4: "Where the observation shows the expectation by itself… the observation is the grounding" | When a grounding sentence is owed | A crash; a link that returns 404 |
| Question 4: the new example of a weak grounding | Example swap | Needs no class. |
| Evidence source: "wherever a reader could take one for another" | When a source label is owed | A mixed reporter and agent transcript; an all-own run |
| Redaction: "Where you changed or removed anything, say… where nothing changed, say nothing" | The redaction note | A redacted token; an untouched public log |
| Version rule: layers "whose behavior the symptom could depend on" | Which layer versions are owed | A deployment chain; a docs typo |
| §8 no-form order: core first, then parts "each only where its condition holds" | Report shape with no form | A library crash; a typo in a page |
| Checklist intro and items: apply only where the rule applies | Checklist scope | A question; a support ticket |

`references/`:

| Sentence | Class | Two inputs |
| --- | --- | --- |
| `colleague-message.md`: Goal row, "Holds where you ask how to do something… a red build… needs none" | How the goal rule applies in chat | A question about how to do something; a red main |
| `colleague-message.md`: "Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim" | Chat messages that link a run | A CI run; a pasted log in a thread |
| `colleague-message.md`: tool versions "only where the failure could depend on them; a failure CI shows too does not" | Reproducer versions in chat | A CI-visible failure; a local-only failure |
| `project-conventions.md` (backlog): drops non-goals as a commonly missing slot; ownership, duplicates and disclosure "need no line in it" | Deletion and boundary | Needs no class. |
| `request-genre.md`: slots now apply "where [their] condition holds" | Request slots | A two-paragraph request; a costly dependency change |
| `request-genre.md`: grounding reworded | Rewording | Needs no class. |
| `worked-cases.md`: Case 7 | A report that is only its core | A misspelled variable; a dead link |

Patch, in `request-genre.md`:

- "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
- Rule 7 makes it a patch twice over.
  - The "no headings" clause restates the closing sentence of `SKILL.md` §8, "one that fits in a few paragraphs carries no headings".
  - The "setting that does not serve you" clause restates the negative-result rule of §3, which this same file already carries in the Alternatives bullet ("a setting you tried that does **not** solve the problem… belongs with the problem statement").
- "Each fact appears once" is also already covered by §7 and §9.

The other sentences have a class and two inputs, or only add a boundary, which rule 4 treats as a fix. The condition clauses added to the checklist items repeat what the new intro already says. I count that as redundancy, not as a patch.

Verdict: contains patches

## Change 4

| Sentence | Class | Two inputs |
| --- | --- | --- |
| §1 Red oracle: "A test nobody has seen red is a claim." | Moved and shortened from "A test the reviewer has only been told exercises the bug is a claim" | Needs no class. |
| §1 Red oracle: "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide" | Which skill owns what the description says | A bug-fix PR; a flaky-test fix PR |
| §1 Red oracle: "where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line" | Kinds of red-run evidence | A regression test; a mutation-found gap |
| §5 table row: detection reworded to "No failing run on the base commit, by the author or by a test-first commit" | Detection no longer depends on PR text | A bug-fix test; a regression test |
| §11 checklist: "and does the pull request show it" removed | Deletion | Needs no class. |

The change takes out text that conflicted with `change-description-authoring`'s Verification rule, "A new test that fails without the change is the default, and the default is not stated". That is rule 3's default fix: change or delete the contradicting text. The delegation names the other skill and restates none of its rules. No sentence adds a rule or a third exception.

One leftover is outside the added sentences. The §3 table row for a bug fix in a private helper still says "the red run on the base commit is in the pull request". That contradicts the new §1 sentence and is worth cleaning up.

Verdict: general change
