## Comments consistent with the code and with each other

**Substantive — the Translation checklist contradicts the public-identifier exception.** [SKILL.md:342](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:342) asks the writer to name a public identifier once, but [the checklist](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:826) says to delete each What-slot sentence that the diff still says. A sentence naming an added flag can meet both conditions. Exempt the public identifier from the checklist’s deletion test; otherwise a writer following the checklist can remove the searchable name. This is a conflict between the rule and its detection under *final-review* §2a.

## Claimed cases covered

There was no separate task statement; the cases below come from the commit message. The analogue is the section that handles each situation:

| Claimed case | Section or detection |
| --- | --- |
| Audit or code-reading discovery; no invented or asserted absent symptom | Commit-body slot 2 and Symptom checklist, lines 90–101 and 803–806 |
| Defect with no symptom by construction | Commit-body slot 2 and Symptom checklist, lines 94–96 and 805–806 |
| Consequence derived through to a caller and marked derived | Lines 98–101 and Symptom checklist |
| Changelog condition for an audit-found defect | Changelog table, line 475 |
| One-hunk translation, including under a reason; public identifier named once | What-slot rule, lines 342–359; checklist conflict reported in item 1 |
| Removed obstacle as a step, not a reason to reject an alternative | Alternatives rule and checklist, lines 369–375 and 832–834 |
| Question answered by verified evidence | Discussion rule and checklist, lines 458–465 and 835–838 |
| Maintainer-only decision retained with evidence | Scope table and Discussion rule, lines 199 and 460–464 |
| Irrelevant question dropped | Discussion rule and checklist, lines 463–465 and 838 |

The change adds no command for a reader to run. No PR title, description, or merge base was supplied, so the PR diff and its claims could not be reviewed.

## Boundaries, partitions, and the negative control

The analogue is the claimed situations and the added-instructions table. The commit reports trials of symptom, translation, alternatives, and discussion drafting, but does not report a negative-control input where an added instruction would be noise or verify that the output did not grow. **Substantive:** add that control and its result; otherwise the trials do not establish that the rules stop where they are unhelpful (*apm-authoring* §4; *final-review* §2a).

Added instructions: 6.

| Instruction | Input it does not serve | What the agent writes there | Condition that ends it |
| --- | --- | --- | --- |
| `:92` “name what found it” | Audit-found defect with a separately observed diagnostic | Discovery alone, omitting the useful diagnostic | “only where no symptom has been observed or verified” |
| `:475` “the condition alone” | Audit-found defect with a separately observed diagnostic | Condition without the diagnostic operators can search for | “only where no symptom has been observed or verified” |

Both rules can suppress evidence that the skill otherwise asks readers to preserve. Apply the boundary consistently to the slot, changelog, and Symptom checklist.

Not findings: `:98`, `:342`, `:371`, `:458`.

## Level, placement, and the environment

The analogue is rule placement and registration. The rules live in the skill, the README describes its scope, and the package manifest, root manifest, and marketplace entry all specify version `1.4.0`. The offline registration gates did not complete: the description checker lacked PyYAML, and `apm pack` could not create its required `.apm` directory in the read-only environment.

## Names by content, not by position

None. The analogue is headings, cross-references, and case names; the changed references identify existing slots or sections.

## The failure report

The analogue is whether the checklist reaches and detects the rules. The public-identifier exception is undermined by the Translation detection, as reported in item 1. The other changed rules have corresponding Symptom, Alternatives, or Discussion checks.

## What the writer says it verified

The analogue is a named good and bad output for each rule. The commit reports repeated blind drafts and their aggregate results, and it explicitly says the current open-question rule and What-slot example were not re-run. The skill supplies before-and-after examples for the audit symptom and translation rules. The reported draft inputs and outputs were not supplied, so their individual results cannot be checked here; the missing negative control is reported under item 3.

## Siblings of the change

None found. The analogue is registration and other text routing to or describing the skill. The README, package manifest, root marketplace entry, and generated marketplace entry reflect this change; the version references agree.

## Cases added at one site

None. The analogue is a rule changed by at least three commits in the review range. The range contains one commit, so it cannot show that pattern.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Translation checklist can delete the required public identifier | Substantive | [SKILL.md:826](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:826) | 1 |
| Trial evidence lacks a negative control | Substantive | [SKILL.md:92](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:92) | 3 |
| Audit-found defects can lose an observed diagnostic | Substantive | [SKILL.md:92](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:92) and [475](agent-packages/change-description-authoring/.apm/skills/change-description-authoring/SKILL.md:475) | 3 |

The drift script was not run because this change contains skill, documentation, and configuration files rather than code members; the offline gates and individual draft results could not be checked for the reasons above.
