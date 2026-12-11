The review found substantive inconsistencies in the ADRs and in the pull request text. The pull request title and description still describe the decisions that this commit reverses.

The claimed cases below come from commit `b6b79c5`; there was no separate task statement. This is a documentation-only review, so each form item uses the documentation analogue. No previous report was supplied. The `docs-page-authoring` skill is not installed. The drift script was not run because the change consists of documentation pages, which have no members for it to parse.

### 1. Comments consistent with the code and with each other

**Substantive — qualify claims about which result a token counts.** [ADR-0091:291](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:291), [A15](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:354), and [ADR-0095:119](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:119) say a 404 gives a token with no matching key `TOKEN_KID_UNKNOWN`. R38 also permits that token to count **no result**: for example, R33 can refuse its on-demand load after an earlier 404. R23 then gives `TOKEN_KEYS_UNAVAILABLE`. Qualify these statements as applying when the token’s result under R38 is the 404. Otherwise, readers can infer the wrong refusal code. This follows `english-developer-style` §4, “Keep a truth condition in the sentence it limits.”

**Substantive — limit the JWKS loading claim.** [ADR-0091:304](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:304) says “every JWKS that a source publishes loads,” but R80 refuses a response over 1 MiB, and R24 excludes entries without a `kid`. State that sharing a `kid` does not by itself cause refusal and that usable entries are loaded, subject to R80. The existing sentence promises an outcome the rules do not provide.

### 2. Claimed cases covered

The documentation sections cover these commit-message cases; no commands were added or changed.

| Claimed case | Section that handles it |
| --- | --- |
| A load ends in an answer, 404, or failure | ADR-0091 R39 |
| A 404 for a provider or realm, with or without loaded keys, retains keys | ADR-0091 R28, R39 |
| An unmatched `kid` after an answer or counted 404 gets `TOKEN_KID_UNKNOWN`; failure or no result gets `TOKEN_KEYS_UNAVAILABLE` | ADR-0091 R23, R38 |
| `TOKEN_REALM_UNKNOWN` is removed; a 404 is not counted as an outage | ADR-0091 R23; ADR-0095 R16 and Justification |
| Required-source 404, discovery versus JWKS 404, and a separate missing-realm code are rejected alternatives | ADR-0091 A14, A15, A17 |
| Multiple usable entries under one `kid` load, any eligible key can verify, and an entry’s `alg` limits it | ADR-0091 R79; A16 rejects refusing the JWKS |
| The response-size rule remains | ADR-0091 R80 |
| Deleted realm, provider or loaded-realm 404, required-source warning, and a new key under an existing `kid` are costs | ADR-0091 Negative consequences |

**Substantive — correct the commit’s user-visible 404 claim.** Commit `b6b79c5` says “A token whose source answered its last load with a 404 and whose kid matches no loaded key gets 401 and TOKEN_KID_UNKNOWN.” R38 can give that token no result when R33 refuses its load, yielding 503. Qualify the claim by the result the token counts under R38. Otherwise the commit message promises a response the rules do not guarantee.

**Substantive — update the pull request title and description to the merge-base diff.** The title says “add TOKEN_REALM_UNKNOWN,” but the diff from `cd2f261` does not add that code. Replace that part of the title with the decision the diff makes.

The description likewise claims:

- R39 treats a 404 as a missing realm only for a realm without loaded keys, while provider and loaded-realm 404s are failures.
- R23 introduces `TOKEN_REALM_UNKNOWN`, and ADR-0095 lists three codes.
- R79 refuses conflicting usable entries under one `kid`, with A13 rejecting partial loading.
- The listed user-visible effects and negative consequences use those decisions.

The diff instead makes every source’s 404 a distinct result mapped to `TOKEN_KID_UNKNOWN`, loads usable entries under the same `kid`, and adds A16 and A17. Rewrite those claims and their user-visible consequences to describe the actual diff. In particular, claim the provider and loaded-realm 404 change and the multiple-key behavior in the description’s change and user-visible slots. Without this correction, a reviewer or operator would be told to expect reason codes and load failures the proposed rules do not give. See `change-description-authoring` §2, “The slots.”

### 3. Boundaries, partitions, and the negative control

**None beyond the findings above.** The documentation analogue covers provider and realm sources, required and non-required sources, keys present and absent, and answer, 404, and failure results. R80 states the 1 MiB boundary and the 404 exception; R79 states the multiple-key and `alg` conditions.

### 3a. Level, placement, and the environment

**None.** The rules and rationale sit in ADR-0091, while the refusal-code index and its rationale sit in ADR-0095, alongside the corresponding existing rules.

### 4. Names by content, not by position

**None.** The changed headings, rule references, and alternatives identify their subjects rather than their position.

### 5. The failure report

**None.** For the documentation analogue, R23, R38, R39, R79, and R80 state the conditions and outcomes a reader can compare against an implementation.

### 6. What the writer says it verified

The change states neither a passing exemplar and failing counterexample for the rules nor a red run or mutation verdict. The commit message states the decisions and consequences, but supplies no verification evidence.

### 7. Siblings of the change

**None beyond the cross-document finding in item 1.** The relevant reason-code references in ADR-0092, ADR-0093, and ADR-0095 point to R23, and ADR-0095’s index no longer lists `TOKEN_REALM_UNKNOWN`.

### 8. Cases added at one site

**None.** Documentation pages have no members to collect for this item.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 404 explanations omit the result counted by the token | Substantive | ADR-0091:291, A15; ADR-0095:119 | 1 |
| The JWKS explanation promises every published JWKS loads | Substantive | ADR-0091:304 | 1 |
| The commit’s user-visible 404 claim omits R38’s exceptions | Substantive | Commit `b6b79c5` | 2 |
| The pull request title and description describe superseded decisions | Substantive | Pull request title and description | 2 |

The claims about the current state of issue #289, pull request #208, ADR-0104 in #329, and the cited architect decisions could not be independently checked under the no-network constraint.
