# Final review: `change-description-authoring` 1.4.0 (`d79c43d..HEAD`, commit `4f69810`)

**Inputs.**
- **Task statement:** none was handed over. The claimed cases come from the commit message and the README hunk.
- **Pull request text and merge base:** none handed over. The pull-request reading of items 2 and 7 was not done.
- **Previous report:** none.
- **Change type:** a skill package, so §2a applies. The drift script was not run, because there are no members to parse. `--history` was not run either, because it parses JVM languages only. Item 8 used `git log` on the file instead.
- **Skills loaded:** `apm-authoring` and `english-developer-style`, from the given directory. I did not load `docs-page-authoring`, because the change has no docs page. I did not use `javadoc-authoring`, because there is no code.

## Item 1: Comments consistent with the code and with each other
Analogue used: every statement the changed files make about each other.

- **Versions:** 1.4.0 is consistent in `apm.yml`, `.claude-plugin/marketplace.json`, the package `apm.yml` and the root `apm.yml`. The other packages stay at 1.3.0, which is correct. The `make check` gate needs `uvx` and the network, so I did not run it.
- **Cross-references:** `§2` (slots), `§3` (changelog) and `§5` (identifiers) point to the right sections.
- **README:** it matches the new rules.
- **Finding 1 (substantive), `SKILL.md:~345-358`:**
  - The new What-slot *After* example says "a caller that runs before startup completes fails at once instead of opening the pool on demand". That puts an outcome in prose.
  - The paragraph right after it says the early caller's `IllegalStateException` "is an outcome, and it goes on its own line".
  - The commit message says the example "no longer puts an outcome in prose". The text contradicts both.
  - A drafter copying the example writes the outcome twice, once in What and once in User-visible changes.
  - Request: the first sentence of the example states only the reason ("the pool opens at startup, so the on-demand opening is no longer needed").
- **Finding 2 (substantive), `SKILL.md:~826` against `~345` and `~683`:**
  - The new Translation checklist item says "delete each sentence of the What slot in turn; where the diff still says it, leave it deleted".
  - The rule above it says a public identifier the change adds, removes or renames is named once, and §5 says readers search the history by it.
  - For a change that adds a system property, the sentence naming it is recoverable from the hunk. Following the checklist deletes it.
  - Request: add "except a public identifier named once (§2, §5)" to the checklist item.
- **Finding 3 (substantive), `SKILL.md:195` (PR Why row, "The problem, the symptom, the condition that reaches it"):**
  - It has no audit-found exception, and no pointer to slot 2's new rule.
  - The commit message says the drafts were pull-request descriptions, so the PR path is the one the change targets.
  - The only coverage is the checklist's Symptom item, which cites §2 and §3 but not the Why slot.
  - Request: add the clause "for a defect an audit or a code reading found, what found it" to the Why row, as was done for the commit slot and the changelog row.
- **Narration:** `before`, `after` and `measured` appear only as labelled examples and evidence, which is allowed.
- **Dense sentences:** "what changed that the diff does not show" reads clearly after the example. None filed.
- **Coined terms:** none. `derived`, `audit`, `translation` and `traced` are ordinary or already used in the skill.

## Item 2: Claimed cases covered
Analogue used: each claimed rule against the section that handles it and the detection that tells a reader whether a text obeys it.

| Claim | Section | Detection |
| --- | --- | --- |
| Audit-found defect: no predicted failure, no "none seen" | slot 2 (`:93`) and slot 2 row (`:81`) | Checklist Symptom item (`:803`) |
| Derived consequence is traced and marked | `:99` | Same checklist item |
| Hunk translation cut, public identifier named once | `:341` | Translation item (`:826`), §7 (`:765`) |
| Rejected alternative is a fact about the merged code | `:370` | Alternatives item |
| Open question answered, kept in Scope, or dropped | `:457` and the Scope row | Discussion item |
| Changelog: condition alone | `:475` | Changelog checklist line (`:842`) |

- **Detection gap:** the Changelog checklist line was not updated for the audit case. The row says "symptom"; the checklist says "category, observable change, symptom, reference...". I'd file it under finding 3 as the same missing carry-over.
- **Commands:** none added.
- **Unclaimed hunks:** the version bumps are claimed by the package's feature commit type, and the README hunk mirrors the rules. None filed.
- **Arithmetic in the commit message:** "Over fifteen blind drafts" does not add up from the stated counts. They are 2, then 10, then 2, which is 14. I cannot check the drafts. This is a taste point, not a request.

## Item 3: Boundaries, partitions, and the negative control

Analogue used: the table of added instructions, plus the control arm of the writer's trial.

- **Trial partitions:** the commit message reports counts for the symptom rule, the retold obstacle and the open question, but none for a change where the new rules are noise.
- **Not re-run:** the current open-question rule and the What example. The message says so itself.
- **No control arm:** no input shows that output did not grow on a non-audit, non-discussion change (`apm-authoring` rule 4). This is also item 6.

Added instructions: 5 (audit-found symptom, derived consequence, translation, alternative as fact, open question). Rows: 1.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:93` "name what found it and end the sentence there" | audit-found defect later reproduced, with a logged exception | "An audit found this." The quoted diagnostic R3 greps for is dropped | "only where no symptom has been observed" |

Not findings: `:99` (the trace requirement ends it for a consequence that is observed), `:370` (it only fires when an alternative is named), `:457` (ends when the question does not bear on the change).

## Item 3a: Level, placement, and the environment
- **None.** The rules sit in the existing sections.
- **Registration:** the manifests are consistent, as in item 1.
- **Unchecked:** the marketplace gate was not run, because it is offline-impossible here.
- **No sentence found that could appear unchanged in any tutorial.**

## Item 4: Names by content, not by position
- **None.** The new text refers to slots by name. `§2, the What slot` is a content reference.

## Item 5: The failure report
- **Rules reached by the checklist:** every new rule has a checklist item, except the changelog audit case, covered under finding 3.
- **Detection strength:** the Translation item detects only hunk-recoverable sentences, which is the rule it is attached to.

## Item 6: What the writer says it verified
- **Stated:** counts for the symptom rule, the retold obstacle and the open question.
- **Not stated:** a bad case and a good case for the final wording of the open-question rule and the What example. The commit message admits this.
- **Missing:** the noise-input check, which is the same gap as item 3.
- **Persists:** the commit message says translation persists in about one draft in two.
- **Request:** one run of a non-fix, no-audit, no-discussion input, showing the output did not grow.

## Item 7: Siblings of the change
- **Set-count sentences:** I searched for the old counts ("five slots", "six slots") and found them unchanged, and still true.
- **Other sites that state slot 2's old behavior:** the Why row at `:195` (finding 3) and the changelog checklist line at `:842`. The commit body "Slot 3" prose at `:123` carries no symptom rule.
- **Research README:** `research/change-description-authoring/README.md` has no case for this change, as the message says.
- **Layout glitch (taste):** at `:459-463`, "wanted. Leave" breaks across lines mid-sentence. This is a harmless reflow.

## Item 8: Cases added at one site
- **Site:** slot 2 and the Symptom rule. Over its recent commits, the audit and code-reading carve-out follows an earlier "say so for absence" rule.
- **Property:** whether the symptom is known (observed, derived, or neither).
- **Inputs tried:** an audit-found defect that was also observed, and a defect found by a customer report with no audit. The first fails, as in the table row above. The second falls under the base slot 2 rule and gets the right answer.
- **Decision:** the first input is a finding, covered by the table row; the property is the subject of finding 3 as well.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| What-slot *After* example puts an outcome in prose, against the rule beneath it | Substantive | `SKILL.md:~345-358` | 1 |
| Translation checklist deletes the public-identifier sentence the rule requires | Substantive | `SKILL.md:~826` | 1 |
| PR Why row and changelog checklist line lack the audit-found carve-out | Substantive | `SKILL.md:195`, `:842` | 1, 7 |
| Slot 2 rule would drop an observed symptom from an audit-found defect | Substantive | `SKILL.md:93` | 3 (table row) |
| No control run showing the new rules add nothing on a non-fix input | Substantive | commit message | 6 |
| Stated draft counts do not add to "fifteen" | Taste | commit message | 2 |
| Mid-sentence line break in the open-question paragraph | Taste | `SKILL.md:~459-463` | 7 |

Checks not done: the `make check` marketplace gate (needs `uvx` and the network). The pull-request text was not handed over, so the pull-request reading was not done.
