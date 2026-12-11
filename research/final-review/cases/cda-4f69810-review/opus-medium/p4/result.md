# Final review: `d79c43d..4f69810`, one commit

**Inputs.** I had no task statement, so the claimed cases come from the commit message alone, as the skill allows. No PR title, description or merge base was handed over, so the PR reading in item 2 was not done. There is no previous report. The change touches only a skill, a README and version fields, so the form is filled through the §2a analogues. I loaded `apm-authoring` and `english-developer-style`. I did not run `comment-drift.py` (neither mode): the change has no code members, and `--history` parses only JVM languages. Item 8 uses `git log -G` on the skill file instead.

## Item 1: comments consistent with the code and with each other
§2a analogue: statements in one file about another, worked examples, and terms.

- **A. The README states a stricter rule than the skill (substantive).** `README.md:28-30` says an audit-found defect gets "neither a predicted failure nor a claim that none was seen". `SKILL.md:98-101` allows a consequence derived from the code, once it is traced and marked as derived. A reader of the index would think derived consequences are banned. Request: "…described by what found it; a predicted failure is written only when traced to what a caller sees and marked as derived." If declined, the index and the skill disagree on the rule.
- **B. The What-slot *After* repeats the slot-3 outcome (substantive).** `SKILL.md:353-354` says "a caller that runs before startup completes fails at once". `:359-360` sends that outcome to "User-visible changes", and `:231` says a fact stated in slot 3 is not restated in slot 2. The commit message also says this example "no longer puts an outcome in prose". Agents copy examples (`apm-authoring` rule 2), so drafts will state the outcome in both slots. Request: "The pool opens at startup, so nothing opens it on demand." The note at `:357` still holds with that wording.
- **C. Where a maintainer-only question goes under §4 rule 5 (substantive).** `SKILL.md:461` says to keep such a question in the Scope slot. Under rule 5 (`:281`, `:608-611`) the description becomes the commit body: it takes the body's shape, has no Scope slot, and keeps reviewer-only content out. The rules conflict, and the likely result is an open question frozen into permanent history. Request: add "or, where §4 rule 5 makes the description the commit body, in a review comment".
- **D. The slot-2 audit rule reads two ways (substantive).** `SKILL.md:91-92` ("name what found it and end the sentence there") and the table cell at `:81` fire for any audit-found defect. That includes one a new regression test reproduces with an exception, which the checklist at `:803-804` lets the writer quote "from an observation". The changelog cell at `:475` reads one way only: "the condition alone". So for that input it drops the literal diagnostic that R3 greps for, which `:511-512` calls costing R3 the whole entry. Request: add "and no failure has been observed or reproduced" to the condition at `:81`, `:92` and `:475`.
- **E. "Translation" is a coined term (substantive).** It appears at `SKILL.md:343` and in the checklist at `:826`. The same file already names the concept "paraphrase of the diff" (`:762`, `:794` "diff paraphrased", and the §8 "Nothing" item "no diff paraphrase"). A reader can't look up "translation", and the §8 checklist now has two items for one check. Request: use "paraphrase of the diff" at both places, and merge the new checklist item with the existing "no diff paraphrase".
- **F. Stacked relative clauses with the pronoun dropped (substantive, `english-developer-style` §4 first row).** "for a defect an audit or a code reading found" at `SKILL.md:81` and `:475`. Request: "for a defect that an audit or a code reading found".

No comment narrates the change.

## Item 2: claimed cases covered
§2a analogue: each claim in the commit message against the section that handles it and its checklist detection.

| Claim | Section | Detection |
| --- | --- | --- |
| Slot 2: audit-found defect described by what found it; changelog names the condition alone | `:81`, `:91-94`, `:475` | Symptom checklist `:803-806` |
| Derived consequence only when traced and marked | `:98-101` | `:804` |
| "Say so" kept for a defect with no symptom by construction | `:94-96` | `:805-806` |
| What slot: a one-hunk sentence is translation; public identifier named once | `:342-347` | Translation `:826` (see item 5) |
| §7 points to the rule | `:762-764` | n/a |
| §2 asks for "what changed that the diff does not show" | `:288` | n/a |
| Rejected alternative is a fact about the merged code | `:370-373` | Alternatives `:832-834` |
| Open questions: answered, kept in Scope, or dropped | `:199`, `:458-464` | Discussion `:835-838` |
| Bad and good example for slot 2 and the What slot | `:92-93`, `:350-355` | n/a |

The version bumps (1.3.0 → 1.4.0) are needed by the claimed change. The message doesn't state them the way the three earlier commits did, but that is not a finding. The change adds no commands.

## Item 3: boundaries, partitions, and the negative control
- **G. Two of the three artifact types have no evidence (substantive).** The rules apply to commit bodies (slot 2), PR descriptions, and changelog entries (`:475`). All fifteen trial drafts were PR descriptions of one pull request. Commit bodies and changelog entries have no evidence. Request: a drafted commit body and changelog entry for the same audit-found defect under the final wording. If declined, the changelog rule ships untried, including the input in D.

Added instructions: 7, no rows.

Not findings: `:98`, `:342`, `:345`, `:371`.

## Item 3a: level, placement, and the environment
None. The rules sit in the skill's existing sections, and the README, the package `apm.yml`, the root `apm.yml` and `marketplace.json` all moved to 1.4.0 together. The umbrella `qubership-repo-essentials` uses a relative path with no version pin. `make check` exits 0 and `make check-descriptions` prints "ok: all 27 skill descriptions are within 1020 characters". No added sentence is generic tutorial text.

## Item 4: names by content, not by position
None. The cross-references are by section and slot name, and slot numbers are the identifiers the slot tables define.

## Item 5: the failure report
- **H. The Translation check is broader than its rule (substantive).** The rule at `:342-347` covers sentences recoverable from one hunk and exempts a public identifier the change adds, removes, or renames. The checklist item at `:826` says to delete any sentence "where the diff still says it". That deletes the identifier sentence the rule requires, and also sentences that summarize across many hunks, which the rule doesn't target. Request: "delete each sentence of the What slot in turn; where one hunk still says it, leave it deleted, except the one naming a public identifier the change adds, removes, or renames."

The other new rules have checklist detections that match them.

## Item 6: what the writer says it verified
The commit gives bad-case and good-case counts: symptom 2/2 → 5/10 → 0/2, retold obstacle 2/4 → 0/4, open question 3/3 → 0/4, translation reduced to about one draft in two. It also says that the rewritten open-question rule and What-slot example were not re-run.

- **I. No check on an input where the new rules are noise (substantive, §2a).** Every draft was of one audit-found defect with an open question. Nothing shows the output did not grow on a description where these rules should not fire, such as a fix with an observed symptom and no open question. Request: one such draft under the final wording, with its length compared to a draft under 1.3.0. If declined, it stays unknown whether the four rules add a "found by" or "open question" sentence where none is owed.

Applying the rewritten What-slot example against the rules myself gives finding B.

## Item 7: siblings of the change
- **J. An older line still requires a symptom string (substantive).** `SKILL.md:134-136` says: "Minimum inline content when an issue exists: one sentence of problem, the identifier, and the symptom string." For an audit-found defect with an issue, that requires the symptom string the new slot-2 rule forbids. Request: "…and the symptom string, or for a defect an audit found, what found it."

Other places that route to or list the package (README, root `apm.yml`, `marketplace.json`, the umbrella's dependency) are updated or don't need to be. Hits under `research/` are history. Other packages that mention "symptom" do not restate this skill's slot rules.

## Item 8: cases added at one site
- **The What-slot paragraph "name the behavioral change, not the artifacts" (`:335-347`):** none. Three commits added a case each: d24e01d (Javadoc, changelog), 51b35c9 (documentation section), and 4f69810 (code hunks). The property is "the sentence says only what the diff already shows". This change replaces the list with that property ("recovers from one hunk"), not with one more case. I tried two inputs it doesn't list: a build-file hunk ("adds a dependency on X") and a test-file hunk in the What slot. The rule deletes both, which is the right answer. The cross-hunk divergence is filed under H.
- **Slot 2 (`:81`, `:91-96`), Symptom checklist, Alternatives, Scope:** none. Each was changed by two commits or fewer (d24e01d and 4f69810).

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A. README says the skill forbids any predicted failure; the skill allows a traced, derived one | Substantive | `README.md:28-30` | 1 |
| B. The What-slot *After* repeats the slot-3 outcome, against `:231` and the commit's claim | Substantive | `SKILL.md:353-354` | 1 |
| C. "Keep it in the Scope slot" conflicts with §4 rule 5, where the description is the commit body | Substantive | `SKILL.md:461` | 1 |
| D. The audit rule reads two ways for a reproduced defect; the changelog drops its diagnostic | Substantive | `SKILL.md:81`, `:92`, `:475` | 1 |
| E. "Translation" is coined where the file says "paraphrase of the diff" | Substantive | `SKILL.md:343`, `:826` | 1 |
| F. Stacked relative clause "a defect an audit or a code reading found" | Substantive | `SKILL.md:81`, `:475` | 1 |
| G. No evidence for the commit-body and changelog partitions | Substantive | `SKILL.md:81`, `:475` | 3 |
| H. Translation checklist is broader than its rule and drops the public-identifier exception | Substantive | `SKILL.md:826` | 5 |
| I. No draft on an input where the new rules are noise | Substantive | commit message | 6 |
| J. "Minimum inline content … the symptom string" contradicts the audit rule | Substantive | `SKILL.md:134-136` | 7 |

Neither mode of `comment-drift.py` was run, and the PR reading of item 2 was not done because no title, description or merge base was handed over.
