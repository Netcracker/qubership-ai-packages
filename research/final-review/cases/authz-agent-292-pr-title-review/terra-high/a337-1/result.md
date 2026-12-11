The review found substantive inconsistencies in the ADR prose and in the supplied pull request title and description. The ADR rules themselves describe the revised 404 and multiple-key decisions, but several explanatory and pull request claims still describe the earlier decision.

The caller supplied no separate task statement, so the claimed cases below come from commit `b6b79c5`. The change consists of documentation pages; I applied the documentation analogues in the form.

## 1. Comments consistent with the code and with each other

**Substantive — the 404 explanation omits the result-selection condition.** [ADR-0095’s justification](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:120) says that a token with no matching key gets `TOKEN_KID_UNKNOWN` after a 404. ADR-0091 R38 can instead give that token no result—for example, when its on-demand load is refused or its wait ends before a qualifying result is stored—and R23 then gives `TOKEN_KEYS_UNAVAILABLE`. Qualify the statement with the token’s result under R38. Otherwise a reader can infer the wrong response from the cited rules.

**Substantive — the justification promises that every JWKS loads.** [ADR-0091’s justification](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:304) says “every JWKS that a source publishes loads,” while R80 refuses an oversized response and R24 and R42 exclude unusable entries. Limit the sentence to the multiple-`kid` case that R79 permits. Otherwise it contradicts the rules an implementer must follow.

## 2. Claimed cases covered

The commit’s claimed situations are addressed in the ADR as follows:

| Claimed situation | ADR coverage |
| --- | --- |
| An answer, a 404, and a failure as load results | ADR-0091 R39 and R23 |
| Provider or realm 404, with or without held keys; retained keys | ADR-0091 R39, R28 and R23 |
| No separate realm code; 404 is not counted as an outage | ADR-0091 R23 and A17; ADR-0095 R16 and justification |
| Required-source 404 and discovery versus JWKS 404 | ADR-0091 A14 and A15 |
| Multiple usable entries under one `kid`; matching `alg`; refusal of the earlier alternative | ADR-0091 R79 and A16 |
| Unchanged response-size limit | ADR-0091 R80 |
| Deleted realm, provider or loaded-realm 404, required-source warning, and a new key under an existing `kid` | ADR-0091 Negative consequences |

No commands were added or changed by this commit.

**Substantive — the commit message overstates the 404 outcome.** Commit `b6b79c5` says a token whose source answered its last load with a 404 and whose `kid` matches no loaded key gets `TOKEN_KID_UNKNOWN` “for every source.” R38’s exceptions can instead yield no result and `TOKEN_KEYS_UNAVAILABLE`. Qualify both the body’s 404 claim and its user-visible claim with the result selected by R38. Otherwise the commit history promises an outcome the ADR does not.

**Substantive — the pull request title and description describe the superseded decision.** The title says “add `TOKEN_REALM_UNKNOWN`.” The description likewise says R39 makes a missing realm distinct, R23 maps it to that code, R79 refuses differing entries under one `kid`, and the corresponding user-visible bullets repeat those outcomes. The diff from the supplied merge base instead removes the proposed code, maps a selected 404 to `TOKEN_KID_UNKNOWN`, and permits the entries as a list. Correct those title and description claims to match the diff, including the required-realm and negative-consequence passages that name the removed code. A reviewer relying on the current text would assess the opposite behavior.

**Substantive — the pull request description omits changes in its diff.** The [R79 hunk](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:148) permits multiple usable keys under one `kid`, and [R39](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:183) changes provider and loaded-realm 404s from failures to 404 results. Claim these changes and their observable outcomes in the description’s **What** and **User-visible changes** slots, as `change-description-authoring` §2 specifies. Without them, the description leaves reviewers unaware of material changes from the merge base.

## 3. Boundaries, partitions, and the negative control

**None.** The documentation rules distinguish provider and realm, keys present and absent, required and non-required sources, answer, 404 and failure, and the response-size boundary. The change carries no trial requiring a control arm.

## 3a. Level, placement, and the environment

**None.** The changed rules and rationale live in the existing numbered ADRs, and the cross-references use the repository’s ADR layout.

## 4. Names by content, not by position

**None.** I checked the changed headings, rule references, and alternative names for positional references that could be named by content.

## 5. The failure report

**None.** The documentation has no checklist or executable detection whose failure report applies to these rules.

## 6. What the writer says it verified

**None stated.** The commit names the decision and its consequences but gives no exemplar and bad case used to verify the rewritten rules. No red run or mutation verdict was supplied; this is a documentation-only change.

## 7. Siblings of the change

**None.** I checked the ADR index and searched the other decision records for the removed code and the affected reason codes. The relevant ADR-0092 and ADR-0093 references point to R23; the ADR-0095 inconsistency is filed under item 1.

## 8. Cases added at one site

**None.** The changed artifacts are documentation pages, which have no members for this item’s history screen.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The 404 explanation omits R38’s result-selection condition | Substantive | ADR-0095 justification | 1 |
| The justification promises that every JWKS loads | Substantive | ADR-0091 justification | 1 |
| The commit message overstates the 404 outcome | Substantive | Commit `b6b79c5` | 2 |
| The pull request text describes the superseded decision | Substantive | Supplied title and description | 2 |
| The pull request description omits material changes | Substantive | Supplied description; ADR-0091 R79 and R39 | 2 |

The drift script was not run because the change contains only documentation; the `docs-page-authoring` skill is not installed, and the cited RFC and linked pull request heads could not be checked without network access.
