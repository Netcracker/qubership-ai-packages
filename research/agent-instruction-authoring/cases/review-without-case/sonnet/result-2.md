## Change 1

Every added or changed sentence is listed below with its class and two inputs.

- **Guarantee of a dependency, split by source** (a base image README gets a Context fact, a decision record gets a citation by what the rule is about).
  - Class: where a record puts a dependency's guarantee, by what the guarantee's source is.
  - Inputs: a base image whose README promises trust-store handling, and a rule of another ADR that a rule here depends on.
- **Context placeholder: "no rule of this record or another is restated (One home)".**
  - Class: Context text that restates a requirement.
  - Inputs: a Context that paraphrases a token-expiry rule, and a Context that copies another record's retry limit.
  - It cites One home and does not restate it.
- **Numbers freeze: the `owner/repo ADR-NNNN Rn` form, and every cited record appears under Related ADRs, except a retired number.**
  - Class: how a citation identifies its target and where the target is linked.
  - Inputs: a rule of a record in another repository, and a rule of a record in the same repository.
  - The retired-number exception points at Record numbers.
- **One home, rewritten.**
  - Cite by number, or by a quote where the record has no numbers. Class: citing a requirement. Inputs: a Negative entry, and a record without numbered rules.
  - Name what the rule is about, not what it decides, when citing another record. Class: cross-record citation. Inputs: "the retry limit of ADR-0031 R4", and a retention rule of another record.
  - The own-record sections that may say what a rule decides: Negative, Open points, Confirmation. This sentence is the boundary of the rule.
- **Cite only what the reader needs.**
  - Class: citations that add nothing for a checker or an approver. Inputs: a Justification with a "see also" to a neighbor record, and a Context that cites a rule the change must merely not break.
  - The sentence "A rule in force applies to every change whether or not it is cited" is the reason for the rule. The sentence "rewrite the citing rule rather than adding a citation" is its repair.
- **Every requirement is a rule: "it cites the rule that states it, not the record".**
  - Class: references from Confirmation or Implementation notes. Inputs: a Confirmation entry, and an Implementation note.
- **No pointer rules: "only repeats a requirement of another rule", plus "give it in the Justification".**
  - Class: rules that add a number and no requirement. Inputs: a rule that repeats an earlier rule's limit for another layer, and a rule that only says another rule applies.
  - It sharpens an existing rule and adds where the approver's link goes. It is not a new rule.
- **Drafting checklist: added rules, plus the pass over every sentence outside Rules that cites a rule.**
  - Class: pre-publication review of citations. Inputs: a Justification that cites rules, and a Consequences entry that cites a rule.
  - These are citations of rules, not restatements.

No sentence is a patch. Each sentence sharpens a rule that already existed or adds a boundary to one.

Verdict: general change

## Change 2

- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: working out the longest wait of a retrying mechanism.
  - Inputs: a deploy step that polls an API in a shell loop, and a client library with a retry policy.
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Class: loops whose deadline is checked between attempts.
  - Inputs: a bash wait loop using `date` arithmetic, and a Python poller using a monotonic clock.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Class: what to request for each kind of regression in failure behavior.
  - Inputs: a CI wait that now hangs for minutes, and a build target that now prints no error text.
- **Removed examples and removed loop arithmetic.** These are deletions and need no class. The new sentences replace the arithmetic.

Every sentence has a class and two different inputs inside the skill's scope.

Verdict: general change

## Change 3

I went through the sentences group by group. Only the groups with a patch are quoted in detail.

**Sentences with a class and two inputs (fixes or boundaries):**
- §3 goal rule: the boundary "A crash, a red build, a typo, or a broken page is its own goal". Inputs: a red build, and a dead link.
- §4 isolation: "Where the symptom sits in the project's own files … no isolation is owed". Inputs: a crash whose trace stops in the project, and a dead link.
- §4 nearest hit definition, and the null-result slot rule (the query goes in a slot or in the note).
- §4 count and dependencies: "Where the count produced several reports…".
- §5 Q4: "Where the observation shows the expectation by itself…" (crash, 404), and the new weak-grounding example.
- §6 attribution label: "wherever a reader could take one for another".
- §6 redaction: "where nothing changed, say nothing".
- §6 version rule: the boundary "whose behavior the symptom could depend on".
- §8 conditional slots for a report with no form, the §11 intro ("An item applies only where the rule it asks about applies"), and the request-genre slot conditions.
- Colleague table: the reproducer-versions row, and the run-link trim row.
- project-conventions: the backlog sentences that drop non-goals and the line for ownership, duplicates and disclosure.

**Patches:**

1. **Worked-cases Case 7:** "The draft for a misspelled environment variable on a configuration page carried five headings: … The report that serves is the core and a title:" and the `LOG_LEVL` report that follows.
   - Rule 6: it quotes the failed draft and its repair as the input of a case. The label "constructed rather than taken from a project" does not change that, and it tests recognition of the example, not following the rule.
   - Rule 2: the example is one more input from the same domain, a typo in a doc.

2. **§8:** "a misspelled name in a document is a title and two sentences (`references/worked-cases.md`, case 7)".
   - Rule 6: it names the one input of Case 7 inside the rule.
   - Rule 2: its class is "a report whose parts fit in a few sentences". A second input in another domain, such as a one-line crash in a script, would not need the typo.

3. **§6 version rule:** "A misspelled name in a README fails under any version of the tool that reads it, and the report gives the page and its commit, not the tool's version (§4)".
   - Rule 6: it is the Case 7 input again.
   - Rule 2: the same typo example is now in §3, §4, §5, §6 and §8.
   - The boundary clause "whose behavior the symptom could depend on" already states the rule. Rule 1 also applies, because the sentence adds nothing to what the agent does.

4. **request-genre intro to the slots:** "each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives".
   - Rule 7: the Alternatives slot in the same file already says it ("a setting you tried that does **not** solve the problem is a negative result… it belongs with the problem statement"), and §3 of the skill owns it. This adds a second copy.

5. **§11 per-item conditions.** Examples: "Goal: where a reader could know another way to what you were doing…", "Ownership: where more than one project could own the defect…", "Duplicates: where the search found something…", "Attribution: where a reader could take one kind of evidence for another…", "Grounding: where the core does not show the expectation…", "Count: … where there are several reports or a related one is known…", and "chain whose version could change the outcome".
   - Rule 7: the new intro already says each item applies only where its rule applies, and "each rule above says when that is". The item clauses restate each rule's condition, so the next edit to one copy leaves two that disagree.

6. **Colleague table, goal row:** "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none".
   - Rule 7: it restates the §3 boundary. The previous "Holds" cited it correctly.

7. **§8 and request-genre headings rule:** "a slot whose condition does not hold is left out, and one that fits in a few paragraphs carries no headings" and "a request that fits in a few paragraphs carries no headings".
   - Rule 7: the "no headings when short" rule is stated three times, once for a defect report and twice for requests. The question slots in `question-and-support-ticket.md` carry no conditions, so the §8 sentence has nothing to apply to for a question.

Verdict: contains patches
