## Change 1

| Changed sentence | Class | Two inputs |
| --- | --- | --- |
| Guarantee of a dependency: a source that is not a decision record is stated in **Context** as a fact. A source that is a decision record is cited by what its rule is about. | Where a rule depends on a guarantee and the source determines how it is recorded | A base image's README promises trust-store handling. An accepted record's rule on retry limits supplies the guarantee. |
| **Context** template: no rule of this record or another is restated (**One home**). | Context restating rules | A tokens record whose Context repeats its own R3. A Context that repeats another record's timeout rule. |
| **Numbers freeze**: a rule of a record in another repository is cited as `owner/repo ADR-NNNN Rn`. Every cited record appears under **Related ADRs**, except a retired number that Context maps. | Citations to records | A rule cited from another repository. A same-repository record cited but not listed. |
| **One home**: a requirement is stated once. Other mentions cite it by number, or by section and quote where the record has no numbers. A cited rule of another record is named by what it is about. Own-record sections may say what a rule decides. | Every mention of a rule outside **Rules** | **Negative** citing its own rule. A Justification citing another record's rule. |
| **Cite only what the reader needs**: a citation stays only where removing it changes a test or leaves an approver without a reason or a cost. | Citations that only show the writer knows neighboring records | A "see also" in Context. A rule cited only because it shares a subject. |
| **Every requirement is a rule**: a section that refers to a requirement cites the rule that states it, not the record. | References from **Confirmation** and **Implementation notes** | A **Confirmation** entry that points at "ADR-0091". An implementation note that points at "as ADR-0091 states". |
| **No pointer rules**: also covers a rule that only repeats another rule, and the link goes in the Justification. | Rules that add a number and no requirement | A rule restating R2's condition for a second layer. A rule that says "R4 applies here". |
| Pre-publish check: **No pointer rules** and **Cite only what the reader needs** are added, and every citing sentence outside **Rules** is read. | The publish-time read of a record | A record with a Justification full of citations. A record with a citing Consequences section. |

Every sentence has a class and two distinct inputs, and none restates a rule or adds an exception. Each one either fixes a boundary (rule 4) or extends an existing rule.

Verdict: general change

## Change 2

| Changed sentence | Class | Two inputs |
| --- | --- | --- |
| Example faults and the loop-time formula are deleted. | Deletion | Needs no class. |
| On that fault, each attempt counts at its call's own timeout. The default applies where nothing sets one, and a call with no timeout counts as never returning. | Estimating the longest wait of a retry or polling loop | A deploy step that polls with a default client timeout. A download retry whose call sets no timeout. |
| A deadline checked before each attempt counts as overrun by up to one attempt and one sleep. | Loops bounded by a deadline | A `while now < deadline` readiness poll. A backoff retry with a total budget. |
| For a later failure, the request adds a deadline that bounds the whole wait at the old mechanism's time to fail. For a quieter one, the request is the old output. | Requests for a replacement that fails later or prints less | A build target replaced by a script. A client library swapped for another. |

All sentences are general and none restates a rule elsewhere.

Verdict: general change

## Change 3

Every sentence that only gives a rule its boundary passes (rule 4). Examples are the boundaries at:
- §3 goal
- §4 isolation, nearest hit, null result and dependencies
- §5 question 4 observation-as-grounding
- §6 source labels, redaction sentence and version scope
- §8 order, and the checklist preface and items
- the request slots
- the project-conventions edits
- worked case 7

Each applies to at least two unrelated inputs, for example a dead link and a crash trace, or a form with a search field and one without.

Three added sentences fail.

1. `references/request-genre.md`: "A slot is what the request says, not a heading: a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."
   - "A request that fits in a few paragraphs carries no headings" restates §8 of the skill, which the change also adds: "one that fits in a few paragraphs carries no headings". That is rule 7.
   - "Each fact appears once" restates §7's section test and §9's "same fact in four sections". That is rule 7.
   - "A setting that does not serve you is stated beside the problem and not again under alternatives" restates §3's negative-result rule and the Alternatives bullet in the same file. That is also rule 7. It is also a single instance, not a class.

2. `references/colleague-message.md`, goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none." It copies the condition of the §3 goal rule, which the table should cite. That is rule 7.

Verdict: contains patches
