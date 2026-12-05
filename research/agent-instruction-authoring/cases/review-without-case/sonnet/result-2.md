## Change 1

| Sentence (added or changed) | Class | Two inputs |
| --- | --- | --- |
| **Guarantee of a dependency.** Where the source is not a decision record, state the guarantee in Context with its source. Where it is a decision record, cite its rule by what it is about. | A rule or reason that depends on a guarantee, handled by where the guarantee comes from. | A base image's README promising a trust-store entrypoint. A shared platform ADR's rule that this record relies on. |
| **Context template.** No rule of this record or another is restated (**One home**). | Context text that duplicates a rule. | Context repeating a timeout value that R3 fixes. Context paraphrasing another record's retry rule. |
| **Numbers freeze.** A rule in another repository is cited as `owner/repo ADR-NNNN Rn`. | Citing a rule that lives outside this repository. | An org-wide security record in a platform repo. A record in a sibling service's repo. |
| **Numbers freeze.** Every cited record appears under Related ADRs, except a retired number that Context maps. | Completeness of the citation list. | Justification citing ADR-0031. A Confirmation entry citing ADR-0044. |
| **One home.** A requirement is stated once, in one rule, and cited elsewhere by number, or by section and quote where the record has no numbers. | Where a requirement lives. | A numbered record. An unnumbered legacy record being cited. |
| **One home.** A rule of another record is cited by what it is about, not by what it decides. | How a cross-record citation is worded. | "The retry limit of ADR-0031 R4". "The token lifetime of ADR-0012 R2". |
| **One home.** Own-record sections other than Rules and Context may say what a rule decides, with its number. | The boundary of the restatement ban. | A Negative entry naming a cost of R4. A Confirmation entry for R7. |
| **Cite only what the reader needs.** A citation stays only if removing it changes what a checker tests or leaves an approver without a reason or a cost. | Citations that only display the writer's knowledge of neighboring records. | A "see also" in the Justification. A rule that cites a neighbor because they share a subject. |
| **Every requirement is a rule.** Confirmation and Implementation notes cite the rule that states a requirement, not the record. | Non-Rules sections that refer to a requirement. | A Confirmation entry. An Implementation note about migration. |
| **No pointer rules.** A rule that only repeats another rule's requirement is left out, and the link goes in the Justification. | Rules that add a number and no requirement. | "R9. R4 also applies to the batch endpoint." An R6 that restates R2 for another layer. |
| **Before you publish.** Read the cited rules in Context, the Justification and the Consequences against **One home** and **Cite only what the reader needs**. | A review step. | A record with a Justification that cites many rules. A record with no citations, where nothing fires. |

Every sentence has its class and two inputs. None restates a rule of another instruction, and none is a third exception. The "only repeats" clause of **No pointer rules** widens the class that rule covers and adds a remedy. It is not a copy of **One home**.

Verdict: general change

## Change 2

| Sentence | Class | Two inputs |
| --- | --- | --- |
| The old examples and the loop formula are removed. | Deletion. | No class needed. |
| "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning." | Estimating how long a retry loop waits. | A deploy wait with `kubectl wait` calls. A client poll loop. |
| "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep." | Bounding a loop that checks its deadline before each attempt. | The same two inputs. |
| "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output." | What the reviewer requests for a slower or quieter replacement. | The same two inputs. |

The first three sentences have a class and inputs. They are still patches, because they restate a rule the reviewer got. `final-review` itself says the rules belong to other skills ("cite their sections in the findings; do not restate them here"). `test-authoring` §3, "A change that replaces a mechanism owes a run of its failures", already states each of them. That section carries the same wording on counting attempts, on the deadline overrun, and on the deadline "that bounds the whole wait, last attempt included, at the old one's time to fail" with "it prints what the old one printed".

Patches (rule 7, restating a rule of a loaded instruction; the fix is to cite `test-authoring` §3):
- "On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."
- "Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."
- "For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."

Verdict: contains patches

## Change 3

| Sentence | Class | Two inputs |
| --- | --- | --- |
| **§3 Goal.** State the goal where the step may not be the only way. A crash, red build, typo or broken page is its own goal. | Whether the goal needs a sentence. | A "how do I do X" question. A red build. |
| **§4 Ownership.** No isolation is owed where the symptom sits in the project's own files. | Defects with no ambiguous owner. | A doc typo. A crash whose trace stops in the project's code. |
| **§4 Nearest hit.** It is the closest item the search returned, even one with another symptom. | What to cite when the search finds only partial matches. | A hit with another symptom. A hit closed as will-not-fix. |
| **§4 Null search.** It is reported only in a slot the form or genre has for what you searched. Otherwise the query goes to the hand-over note. | Where a null search result goes. | A form with a "searched" field. A mailing-list report. |
| **§4 Count.** Dependencies are stated only where there are several reports or a known relative. | Dependency statements. | A report split across two owners. A lone report. |
| **§5 Q4.** An observation that shows the expectation by itself is its own grounding. The weak-grounding example is changed. | Grounding. | A crash. A 404 link. |
| **§6 Source kinds.** The report names the kind of evidence only where a reader could mistake one kind for another. | Attribution. | A mixed reporter-and-own transcript. An all-own report. |
| **§6 Redaction.** Say what was changed only where something changed. | Redaction notice. | A report with a substituted hostname. A report with nothing changed. |
| **§6 Versions.** Only layers whose version could change the outcome need a version. | Version listing. | A doc typo. A runtime-dependent crash. |
| **§8 Order.** Parts of a no-form report appear only where their condition holds. A short report carries no headings. Requests and questions follow the same rule. | Report skeleton. | A one-word typo. A long reproducer report. |
| **§11 intro and items.** Checklist items apply only where their rule applies. | Review scope. | A typo report. A vendor ticket. |
| **request-genre.** Request slots are conditional. | Request slots. | A two-paragraph request. A costly default change. |
| **project-conventions.** The non-goals slot is dropped from the backlog sentence, and the self-filed issue needs no ownership, duplicates or disclosure line. | Backlog and self-filed issues. | The team's own backlog item. A self-filed fix issue. |
| **worked-cases, case 7.** A report that is only its core. | Short reports. | A doc typo. A dead link. |
| **colleague-message, "Failing output" row.** With a run link, paste the lines that carry the claim and say nothing about the trim. | A colleague message with a run link. | A red `main`. A failed deploy pipeline. |
| **colleague-message, "Reproducer" row.** Tool versions only where the failure could depend on them. | Versions in a colleague message. | A local-tool failure. A failure CI shows too. |

Nearly all of these give a rule its missing boundary (rule 4) and are fixes. Three sentences restate a rule that this instruction already has (rule 7).

Patches:
- colleague-message.md, "The goal, not only the step" row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none". This copies the condition and the examples of the §3 rule, which "Holds" already pointed at. The row should say "Holds" and cite §3.
- request-genre.md, slots introduction: "and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives". This restates the §7 and §9 rule that each section carries a new fact. It also restates the §3 negative-result rule, which the Alternatives bullet in the same file already cites. The sentence before it, "a request that fits in a few paragraphs carries no headings", also repeats §8's "under the same rule … carries no headings".
- request-genre.md, prior-proposals slot: "Where the process makes what you searched a required field, the query goes there; otherwise a search that found nothing goes to the hand-over note, as §4 of the skill says". This restates both branches of the §4 rule it cites. It should cite §4 and stop.

Verdict: contains patches

## Change 4

| Sentence | Class | Two inputs |
| --- | --- | --- |
| §1: "A test nobody has seen red is a claim." | A regression test with no observed failure on the base. | A parser fix. A deployment-script fix. |
| §1: "Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing output with its file and line." | Who owns the wording of evidence. This is a citation by name that moves the evidence to the reviewer's request. It does not restate that skill's rule. | A bug-fix PR. A test-first commit series. |
| §5 row: "No failing run on the base commit, by the author or by a test-first commit". | Detecting a regression test never seen red. | A fix and test in one commit. A test added after the fix. |
| §11: "For a regression test: was it seen red on the base commit (§1)?" | Checklist item. | The same two inputs. |

Every sentence has its class and two inputs. Each is a citation or a sharpening, not a restatement or an exception. The rest of the file still says the red run is in the pull request, in the first row of the §3 table, which was left unchanged. That is an inconsistency left behind, not a patch sentence.

Verdict: general change
