## Comments consistent with the code and with each other

**Substantive — R39 gives two results to a 5xx response containing a JWKS.** [ADR-0091 R39](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:183) calls a response an answer when it contains a JWKS within R80’s limit, but also lists a 5xx as a failure. State which result applies when a 5xx body contains a `keys` array. Otherwise implementers can assign different codes and retain different keys for the same response.

**Substantive — The 404 explanations omit R38’s condition.** [ADR-0091’s justification](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:291) and [ADR-0095’s justification](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:119) say that a token with no matching key gets `TOKEN_KID_UNKNOWN` after a 404. Qualify both with the token’s result under R38 being that 404. A token whose on-demand load R33 refused, for example, has no result and gets `TOKEN_KEYS_UNAVAILABLE`. This applies the condition-in-the-sentence rule in `english-developer-style` §4.

**Substantive — The JWKS justification overstates what loads.** [ADR-0091](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:304) says “every JWKS that a source publishes loads,” although R80 refuses one over 1 MiB and R24 and R42 exclude unusable entries. Limit the statement to the handling of usable entries that share a `kid`; otherwise a reader can infer that the size and usability rules no longer apply.

**Substantive — The added-key consequence is unconditional.** [ADR-0091’s negative consequence](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:400) says a token signed by a newly added key under an existing `kid` gets an error until an answer loads it. If the added entry has the same key material as a held entry that permits the token’s algorithm, the held key can already verify it. State the consequence for a token that none of the held keys can verify; otherwise it contradicts R79.

The documentation-page authoring skill is not installed; this item uses the final-review form’s documentation analogue and the available English style skill.

## Claimed cases covered

There was no separate task statement, so the cases come from commit `b6b79c5` as requested. This is an ADR change: the sections below are the documentation analogue of tests.

| Claimed case | Section handling it |
| --- | --- |
| A 404 for a provider or realm, with or without held keys, retains keys and gives an unmatched `kid` `TOKEN_KID_UNKNOWN` | ADR-0091 R23, R28, R38, R39 |
| An answer, 404, and failure are distinct load results | ADR-0091 definition of Result and R39 |
| A required source’s 404 is not a failure; discovery and JWKS-address 404s count alike | ADR-0091 A14 and A15 |
| No missing-realm reason code; 404 is not classified as an outage | ADR-0091 A17; ADR-0095 R16 and justification |
| Multiple usable entries under one `kid`; any matching key can verify; an entry’s `alg` restricts it | ADR-0091 R79 |
| Rejecting the entire JWKS is an alternative; R80 remains | ADR-0091 A16 and R80 |
| Deleted realm shares the invented-`kid` code; provider and held-key realm 404s give 401; a later required-source 404 logs no warning | ADR-0091 Negative consequences |
| An added key under a held `kid` starts no on-demand load | ADR-0091 Negative consequences; the unconditional error claim needs the correction in item 1 |

The change adds no command to run. The commit claims the changed rules and consequences.

**Substantive — The pull request title and description describe the superseded design.** The title says “add `TOKEN_REALM_UNKNOWN`,” but the PR diff does not add it. In the description, the claims that R39 treats provider and held-key realm 404s as failures, R23 adds `TOKEN_REALM_UNKNOWN`, R79 refuses differing entries, A13 rejects partial loading, and ADR-0095 R16 lists three codes are false for the supplied merge-base diff. The corresponding user-visible bullets and the stated 404 and refused-JWKS costs are false too. Correct those claims to the final 404 and multiple-key rules, including their current user-visible outcomes and costs. Otherwise reviewers and users will assess behavior the PR does not specify. The diff’s changes are claimed once that correction is made; `change-description-authoring` §2 places outcomes in the user-visible slot and costs with the rationale or scope they inform.

## Boundaries, partitions, and the negative control

**Substantive — R39 does not partition a 5xx body that is also a JWKS.** The request and consequence are filed under item 1. The documentation analogue otherwise distinguishes required and non-required sources, held and absent keys, discovery and JWKS requests, and the answer, 404, failure, and no-result outcomes. R80 gives the 1 MiB boundary.

## Level, placement, and the environment

None. The rules and consequences are placed in ADR-0091, and the reason-code table and explanation are in ADR-0095, beside the existing rules they amend. `git diff --check` passed.

## Names by content, not by position

None. The changed headings, rule references, and alternative names identify their content rather than their position.

## The failure report

None. The ADR states the result and reason code for each specified outcome; the contradictory 5xx partition is filed under item 1.

## What the writer says it verified

The commit states no verification evidence or examples that were run. The change contains no test or trial whose red run or mutation verdict could be assessed.

## Siblings of the change

None. The other current ADR references found for `TOKEN_KID_UNKNOWN` and `TOKEN_KEYS_UNAVAILABLE` are consistent with the R23 cross-reference; ADR-0091 and ADR-0095 contain the affected reason-code list. The conflicting explanations in those files are filed under item 1.

## Cases added at one site

None. Documentation pages have no members for this item’s history screen.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| A 5xx containing a JWKS has two specified results | Substantive | ADR-0091 R39 | 1 |
| The 404 explanations omit the token’s R38 result | Substantive | ADR-0091 and ADR-0095 justifications | 1 |
| The justification says every published JWKS loads | Substantive | ADR-0091 justification | 1 |
| The added-key consequence assumes every such token fails | Substantive | ADR-0091 Negative consequences | 1 |
| The PR title and description describe the superseded design | Substantive | Supplied PR title and description | 2 |

The drift scripts were not run because this change contains only documentation, for which the skill says they have nothing to parse; the offline documentation gate was not run because the repository’s lint target requires external tools and network-dependent setup.
