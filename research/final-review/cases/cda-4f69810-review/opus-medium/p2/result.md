# Final review: `d79c43d..HEAD` (4f69810, change-description-authoring 1.4.0)

There was no task statement, so I took the claimed cases from the commit message alone. This change has no code: it edits a skill (`SKILL.md`), its README, and the version in three manifests. I filled each item through its §2a analogue and loaded `apm-authoring` and `english-developer-style`. I ran `comment-drift.py` both normally and with `--history`. Both printed nothing, as expected, because the script does not parse Markdown. No pull request title, description, or merge base was handed over, so I did not read a pull request. There is no previous report.

The change has seven substantive findings. Six are requests; the seventh, under Item 6, only records evidence the commit does not give. The most important one: the new Translation rule deletes the behavioral-change sentence of the skill's own existing PR example.

## Item 1: comments consistent with the code and with each other
*Analogue used: statements the change makes about other parts of the skill, and rules that conflict with each other.*

- **The Translation rule conflicts with the What slot.** `SKILL.md:342` says a sentence whose content the reviewer can recover from one hunk is translation. The checklist at `:826` says to delete each What-slot sentence that the diff still says. But the What slot (`:196`) asks for "the behavioral change", and in a one-hunk fix that change is exactly what the hunk shows. The skill's own *After* at `:254`, "The orphan sync is requeued with backoff on failure instead of being dropped", fails the new rule, and an agent following `:826` deletes it. That leaves a What slot with only the rejected alternative. The README line ("A sentence the reviewer recovers from one hunk is cut even when it carries a decision") repeats the overreach.
  - **Request:** limit the rule to sentences that name an edit (`X is removed`, `Y now calls Z`) rather than the behavior a reviewer judges. Give `:826` the same limit, for example "…where the diff still says it and the sentence names an edit, not the behavioral change".
- **"Condition alone" conflicts with "quote the diagnostic everywhere".** `:81` (the skip column) and `:475` (changelog part 3) tell an audit-found defect to give the condition alone. `:520` says to quote the diagnostic as a literal everywhere it appears. The two collide when an audit-found defect also has a regression test that fails with a real exception (`:397` names that test). Following `:475`, the agent drops the exception class R3 greps for.
  - **Request:** limit both to defects with no observed or reproduced failure, for example "for a defect an audit or a code reading found and nothing has reproduced, …".
- **The open-question rule conflicts with the decision test.** `:463–464` says "Leave a question out only when it does not bear on this change". `:299` says to delete a paragraph that no review decision depends on. A question from the thread that bears on the change but affects no review decision (for example, which log level to use) must be kept under the first rule and cut under the second. The Discussion checklist at `:838` repeats the first rule.
  - **Request:** "…only when it does not bear on this change, or when no review decision depends on its answer".
- **Dense sentence, a stacked relative with the pronoun dropped (`english-developer-style` §4):** "for a defect an audit or a code reading found" at `:81` and `:475`. At `:475` it is also followed by the elliptical "the condition alone".
  - **Request:** "for a defect that an audit or a code reading found, …" in both places.
- **Coined term: "translation".** It appears at `:342–343` ("is translation") and as the checklist label `Translation:` at `:826`. The skill's existing word for the same concept is "paraphrase": "No paraphrase of the diff" at `:762`, "diff paraphrased" at `:794`, and "no diff paraphrase" at `:860`. The base has no "translat" anywhere in the package.
  - **Request:** use "paraphrase of the diff" at `:342–343` and `:826`, and in the commit subject's wording if it is reworded.

Not findings:
- The statements that §7 points to the What-slot rule (`:763`) and that §2 asks "what changed that the diff does not show" (`:288`) both check out.
- The README bullets match the rules they summarize. The only exception is the Translation overreach noted above.

## Item 2: claimed cases covered
*Analogue used: each claim in the commit message against the section that handles it, and its checklist detection.*

| Claim | Section | Detection |
| --- | --- | --- |
| Audit-found defect: name what found it, end the sentence | `:91–93`, `:81` | Symptom `:803–806` |
| Changelog: condition alone | `:475` | **none**. The `Changelog:` item `:842` is unchanged. |
| Derived consequence: traced and marked as derived | `:98–101` | Symptom `:803–804` |
| "Say so" kept only for "by construction" | `:94–96` | Symptom `:805–806` |
| What slot: one-hunk sentence is translation; public identifier named once | `:342–347` | Translation `:826` (see Item 5) |
| §7 points to the rule; §2 asks "what the diff does not show" | `:762–764`, `:288` | n/a |
| Rejected alternative: a fact about the merged code; an obstacle the change removes is a step it took | `:370–374` | Alternatives `:833–834` |
| Open questions: answered, kept in Scope, or dropped | `:458–464`, `:199` | Discussion `:835–838` |
| Bad and good examples for slot 2 and the What slot | `:92–93`, `:349–355` | n/a |

- **Finding:** the commit says "Each fix therefore … has a checklist item", but the changelog's condition-alone rule (`:475`) has none.
  - **Request:** add a clause to `:842`, such as "…for an audit-found defect, the condition alone (§2)?", once Item 1 has limited the rule.

Reading the other way: the only hunks outside the skill text are the version bump from 1.3.0 to 1.4.0 in `apm.yml`, the package `apm.yml`, and `marketplace.json`. Each of the three earlier commits on this skill made the same bump, and `--check-versions` requires the three to match. They are generated as part of the claimed change, so they are not a finding.

The skill tells the reader to run no commands, so there is no command to check.

## Item 3: boundaries, partitions, and the negative control
*Analogue used: the claimed situations as partitions, plus the table of added instructions.*

- The partitions are: audit-found defect versus observed defect versus no symptom by construction; commit body versus PR description versus changelog. The three instructions whose failing inputs collide with another rule (Translation `:342`, condition alone `:475`, open questions `:463`) are filed under Item 1, as §2a step 2 requires.
- Neither the commit body nor the PR description has a negative control for an audit-found defect that also has a reproduced symptom. That case is the conflict filed under Item 1.

Added instructions: 8, no rows.

Not findings: `:94`, `:98`, `:371`, `:91`.

## Item 3a: level, placement, and the environment

- **Gate:** `scripts/check-skill-descriptions.py` passed ("ok: all 27 skill descriptions are within 1020 characters"). `apm pack --check-versions --check-clean --dry-run` needs `uvx` and the network, so I did not run it. By eye, all three versions read 1.4.0.
- **Placement:** each rule sits in the slot or subsection it governs, and the What-slot rule sits next to its doc-comment sibling at `:334–340`.
- **No sentence is generic tutorial text:** each carries a measured failure.

None.

## Item 4: names by content, not by position

- **Finding:** `:475` cites "(§2, slot 2)". §2 has two slots numbered 2: the commit body's *Impact and trigger* and the PR description's *What*. Read from inside the changelog section, either one fits.
  - **Request:** "(§2, commit body slot *Impact and trigger*)".

The checklist's "(§2, the What slot)" at `:763` already names its slot by content.

## Item 5: the failure report
*Analogue used: each rule's detection is in the checklist, and each detection checks the rule it is attached to.*

- **Finding:** the Translation detection at `:826` ("delete each sentence… where the diff still says it, leave it deleted") contradicts the exception at `:345–347`. A sentence that names a renamed system property or flag is in the diff, so the check deletes the identifier the rule says to name once.
  - **Request:** add "…except the sentence that names a public identifier the change adds, removes, or renames" to `:826`.

The other new detections (Symptom, Alternatives, Discussion) check the rules they are attached to.

## Item 6: what the writer says it verified

The commit reports blind-draft counts for the symptom rule, the obstacle rule, and the open-question rule, and it says that hunk translation persists in about one draft in two. It also says plainly what was not re-run: the current open-question rule and the revised What-slot example.

- **Finding:** §2a asks, for an instruction added after a bad output, for an input where the item is noise and a check that the output there did not grow. No such check is stated for any of the eight instructions. The rewritten Translation rule was also not re-applied to the skill's existing PR example at `:254`, which it now fails (Item 1).
  - The evidence is the writer's to state, so this item records the gap; the fix it calls for is Item 1's.

## Item 7: siblings of the change

- **Places that route to this skill:** the `marketplace.json` and `apm.yml` entries are updated. The descriptions are unchanged, and the scope did not widen. Cross-references in `docs-page-authoring`, `problem-report-authoring`, `test-authoring`, and `qubership-repo-essentials` refer to the skill as a whole, and none of them restates a changed rule.
- **`english-us-developer-style` and `english-uk-developer-style` §7** (commit messages, changelog): they defer to this skill and state no symptom-absence rule.
- **Within this file:** the sentence at `:210`, "Slot 5 answers the two questions…", now sits beside a Scope slot (`:199`) that also carries maintainer questions. The sentence still holds, because the two questions are about reviewers, so I am not filing it.

None.

## Item 8: cases added at one site

The range holds one commit, and no merge base for a pull request was handed over. Every rule changed here therefore has one change in the range, which is below the three-change threshold. Outside the range, the earlier commits 985bf80, 51b35c9, and d79c43d touched other sections.

None.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Translation rule and checklist delete the behavioral-change sentence the What slot asks for; the skill's own *After* fails it | Substantive | `SKILL.md:342`, `:826`, `:254` | 1 |
| "Condition alone" for audit-found defects drops a reproduced diagnostic that `:520` says to quote | Substantive | `SKILL.md:81`, `:475` | 1 |
| "Leave a question out only when…" conflicts with the decision test at `:299` | Substantive | `SKILL.md:463`, `:838` | 1 |
| Stacked relative "a defect an audit or a code reading found" | Substantive | `SKILL.md:81`, `:475` | 1 |
| "translation" coined where the skill says "paraphrase" | Substantive | `SKILL.md:342`, `:826` | 1 |
| Changelog condition-alone rule has no checklist item, despite the commit's claim | Substantive | `SKILL.md:475`, `:842` | 2 |
| "(§2, slot 2)" is ambiguous between two slots numbered 2 | Substantive | `SKILL.md:475` | 4 |
| Translation checklist removes the public identifier the rule says to keep | Substantive | `SKILL.md:826` | 5 |
| No noise-input check for the added instructions | Substantive | commit message | 6 |

I did not run `apm pack --check-versions --check-clean --dry-run`, because it needs network access to fetch `apm-cli` through `uvx`.
