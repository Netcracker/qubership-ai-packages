Reviewed `b6b79c5` against `08d388eada7b9275a856cc406feabcf2854192c9` and the open pull request text against `cd2f261df256068d30736f348fd61ef53193a522..HEAD`. No separate task statement was supplied, so the commit message is the source of the claimed cases. Both diffs contain only ADR changes. The review uses the documentation analogues in final-review §2a. No files were changed.

## 1. Comments consistent with the code and with each other

- **Substantive — R39 leaves the answer and failure cases overlapping.** “When the source returned a JWKS” does not require a successful HTTP response, while the failure case lists a 5xx. A 5xx carrying a `keys` array can satisfy the answer wording and lead an implementer to replace held keys. Require a successful JWKS response for an answer, classify 404 by status before reading its body, and classify other unsuccessful responses as failures. [ADR-0091 R39](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:183)
- **Substantive — the R79 justification promises that “every JWKS that a source publishes loads.”** R80 still refuses an oversized JWKS, and R79 only loads usable entries. Limit the claim to usable entries in an accepted response. Otherwise an implementer can read the justification as overriding the response limit. This is a missing truth condition under English developer style §4. [ADR-0091 justification](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:304)
- **Substantive — the 404 justifications omit the result-selection and header conditions.** “A 404 says that no keys are at the address the agent asked” also covers a discovery address, where the request was for metadata. Both justifications then say the token gets `TOKEN_KID_UNKNOWN` based on the 404 and an unmatched `kid` alone. R38 can exclude that 404 and yield `TOKEN_KEYS_UNAVAILABLE`. When R38 selects the 404, only the `Authorization` path maps the verification failure to HTTP 401. State the status observation, the R38 condition, and the two header outcomes separately. The current prose can lead a reader to expect 401 during an unfinished load or for an `Incoming-Token`. See English developer style §4, “Keep a truth condition in the sentence it limits.” [ADR-0091 justification](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:291), [ADR-0095 justification](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:119)
- **Substantive — the required-source consequence treats loaded keys as proof that the Pod is ready.** “After the source has keys, a 404 that starts later leaves the Pod ready and logs no warning” also covers a Pod still waiting for another required source or a policy snapshot under R14. State that the 404 preserves readiness for an already-ready Pod. Specify in R19 and the consequence when the required source stops emitting load warnings, so an operator can tell which signal to expect during startup. [ADR-0091 readiness rules](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:115), [ADR-0091 consequences](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:394)

## 2. Claimed cases covered

The documentation analogue maps each commit claim to the rule that lets a reader classify the case.

| Claim from `b6b79c5` | Where the ADR handles it |
| --- | --- |
| An answer, a 404, or a failure ends a load. Discovery, discovered JWKS, and direct JWKS requests can produce the 404 result. | ADR-0091 R39 and A15, with the answer/failure overlap in item 1. |
| A provider or realm 404, with or without held keys, preserves those keys and maps an unmatched `kid` to `TOKEN_KID_UNKNOWN` when that result applies. A deleted realm and an invented `kid` share the refusal code. | ADR-0091 R23, R28, R38, R39 and Negative consequences. ADR-0095 R16 and Justification. |
| Required-source 404s use the same mapping. Startup readiness still requires keys, and a later 404 can be silent. A dedicated missing-realm code is rejected. | ADR-0091 R14, R17, R19, R20, R81, A14, A17 and Negative consequences. The warning and readiness qualification is in item 1. |
| Same-`kid` usable entries form a list. Any matching signature can pass. An explicit `alg` limits the entry, including the RS256/PS256 example. The old alternative disappears and rejection of the JWKS becomes an alternative. | ADR-0091 R79, Justification and A16. A13 is removed. |
| The 1 MiB rule stays. A key added under a held `kid` does not trigger an on-demand load. | ADR-0091 R80, R29, R32 and Negative consequences. The latter’s acceptance condition is in item 3. |

The commit adds no reader commands. Its single-commit diff has no additional rule, version, or dependency change outside those claims.

- **Substantive — the commit’s user-visible 404 line promises too much.** “A token whose source answered its last load with a 404 … gets 401 … for every source” treats the latest 404 as sufficient and treats every token as an `Authorization` token. Revise the outcome in `b6b79c5` to say that verification returns `TOKEN_KID_UNKNOWN` when R38 selects a 404 for an unmatched `kid`. That gives HTTP 401 in `Authorization`. An `Incoming-Token` failure follows ADR-0095 R3 and can continue to policy evaluation. Present these as outcomes of the proposed rules. The diff changes no runtime code. See change-description-authoring §2, “Commit body.”
- **Substantive — the pull request title says “and add `TOKEN_REALM_UNKNOWN`.”** The code appears in neither the merge base nor the final ADRs. Remove that claim from the title. “`docs(adr): define How ADR-0091 R39 classifies key-load responses`” preserves its supported subject. See change-description-authoring §2, “Pull request title.”
- **Substantive — the pull request description still claims the earlier missing-realm design.** Its opening says the redesign “answers the first question with a reason code of its own.” The R39 and R23 bullets, the first user-visible bullet, and the “three codes” sentence carry that same claim. Revise them to describe the 404 result for every source and the two codes in R23. A keyless realm already got `TOKEN_KID_UNKNOWN` at the merge base. The changed 404 cases are providers and realms with held keys when R38 selects the 404 for an unmatched `kid`. Keep the supported ADR-0092 R8 statement. See change-description-authoring §2, “What” and “User-visible changes.”
- **Substantive — the pull request description still claims duplicate-key rejection.** “Loads usable entries under one `kid` as one key,” “A13 rejects,” and “different key material [or] a different `alg` … fails the load” contradict R79 and A16. The corresponding Negative consequences also attribute rejection to this case. Replace those claims with list-based verification and per-entry `alg` matching. Keep the separate R80 size refusal. Otherwise reviewers will expect the exact opposite behavior for overlapping keys.
- **Substantive — two pull request bullets misstate when a result or diagnostic applies.** “Stored during the wait” uses the token’s wait as the cutoff. R38 uses the start of the on-demand load, which can precede a joining token’s wait. R81’s “address and status” also misses the error when a request has no HTTP response. Use the load-start cutoff and the status-or-error diagnostic so joined requests and timeouts are described correctly.
- **Substantive — the pull request description omits consequences in the final diff.** Its “Negative consequences state the costs” paragraph leaves out the possible lack of a load warning after a required source has recovered at startup, and the delay in picking up a new key under a held `kid`. It also leaves out the `Incoming-Token` consequence of the widened 404 rule: evaluation can proceed without the user token where the prior failure classification ended the request with 503. Add these to the What or User-visible changes slot, grounded in ADR-0091 R29, R32, R79 and its Negative consequences, and ADR-0095 R3. Correct the warning qualification in item 1 before summarizing it. See change-description-authoring §2, “The slots.”
- **Substantive — the pull request description presents #208 as “the keys code of these rules” while saying it returns `TOKEN_REALM_UNKNOWN`.** Those statements cannot both describe the final contract. State which rules the separate implementation covers and identify the remaining alignment in the Scope slot. The current wording can lead a reviewer to treat incompatible behavior as implemented. See change-description-authoring §2, “Scope” and “Verification.”

## 3. Boundaries, partitions, and the negative control

The ADR partitions cover provider and realm sources, required and optional sources, and empty and populated key sets. A successful empty JWKS is an answer that can clear held keys. A 404 is the retention control. R80 permits exactly 1 MiB on size grounds, refuses the next byte after decompression, and excludes 404 bodies from reading.

- **Substantive — the same-`kid` rotation consequence overstates both ends of the refusal window.** “Such a token gets `TOKEN_SIGNATURE_INVALID` or `TOKEN_ALG_NOT_ALLOWED` until a load of the source ends in an answer” also covers a newly listed entry whose signature a held eligible key already verifies. Conversely, an empty JWKS is an answer without the new key. State the refusal condition in terms of the held eligible keys and the recovery condition in terms of loading an eligible key that verifies the token. Include the positive control where one candidate fails and another verifies. [ADR-0091 R79](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:148), [ADR-0091 consequences](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:400)

## 3a. Level, placement, and the environment

none. The documentation placement follows the repository’s ADR layout, with load and verification rules in ADR-0091 and handler outcomes in ADR-0095. The repository’s Markdown lint configuration reported zero issues across the four PR files. Lychee checked 20 links offline with zero errors and one exclusion. Both diff ranges passed `git diff --check`.

## 4. Names by content, not by position

none. The documentation headings and cross-references identify their subjects or use stable rule IDs, whose numbering the ADR index reserves across edits. [ADR index](docs/decisions/README.md:6)

## 5. The failure report

none. The documentation provides a reason-code lookup in R23 and R16 and names the deciding request, source, result, and status or error in R81. The discrepancy in the PR’s description of those fields is recorded in item 2.

## 6. What the writer says it verified

none. The documentation supplies examples but the commit and PR text record no verification run. Reading the old and new rules confirms that a discovery 200 followed by a JWKS 404 changes from a missing-realm result or failure to a 404 result. A same-`kid` JWKS with distinct usable keys changes from rejection to loading both, and R79’s RS256/PS256 example still rejects the algorithm mismatch. These are inspections of the proposed contract.

## 7. Siblings of the change

- **Substantive — the PR’s sibling edits to ADR-0092 R2 and ADR-0093 R3 cite R23 as the source of `TOKEN_KEYS_UNAVAILABLE`, although R37 can emit it directly.** At the realm limit, both header paths still owe the 503 in ADR-0095 R2 and R3. ADR-0095 R16 correctly includes R37. Define the exceptions by the emitted code and cite both source rules where useful. Otherwise a handler written against ADR-0093 R3 alone could continue policy evaluation after an `Incoming-Token` is refused under R37. [ADR-0091 R37](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:176), [ADR-0092 R2](docs/decisions/20261029-authz-agent-adr-0092-tokens-in-authorization.md:64), [ADR-0093 R3](docs/decisions/20261029-authz-agent-adr-0093-tenant-of-a-decision.md:66)

The ADR index and the related ADR-0094 and ADR-0096 references carry no competing 404 or same-`kid` rule. The local Go implementation still documents and implements a single-key lookup. The PR scope finding in item 2 covers the distinction between the proposed rules and their implementation.

## 8. Cases added at one site

none. The PR range contains only documentation pages, which have zero members under the item 8 analogue.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Answer and failure overlap on HTTP error responses | Substantive | ADR-0091 R39 | 1 |
| Justification promises all JWKS responses load | Substantive | ADR-0091:304 | 1 |
| 404 justifications omit result selection and header effects | Substantive | ADR-0091:291, ADR-0095:119 | 1 |
| Required-source consequence overstates readiness and warning behavior | Substantive | ADR-0091:394 | 1 |
| Commit outcome promises 401 outside its conditions | Substantive | `b6b79c5`, user-visible 404 line | 2 |
| Title claims a reason code absent from the PR diff | Substantive | PR title | 2 |
| Description still gives a 404 the missing-realm code | Substantive | PR description, opening, rules and outcomes | 2 |
| Description still claims duplicate-key rejection | Substantive | PR description, R79 and outcomes | 2 |
| Description narrows the wait result and warning diagnostics | Substantive | PR description, R38 and R81 | 2 |
| Description omits three consequences of the revised rules | Substantive | PR description, Negative consequences | 2 |
| Description claims incompatible implementation coverage | Substantive | PR description, #208 paragraph | 2 |
| Same-`kid` rotation consequence overstates the refusal window | Substantive | ADR-0091:400 | 3 |
| Handler cross-references omit the R37 path to 503 | Substantive | ADR-0092 R2, ADR-0093 R3 | 7 |

The drift script was skipped under final-review §2a because the diff is Markdown only. `docs-page-authoring` was unavailable in the supplied skills directory, and offline access prevented independent verification of the cited RFC, external issue and PR claims, and the two commit objects absent from the checkout.
