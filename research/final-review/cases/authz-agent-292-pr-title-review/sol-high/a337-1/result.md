Reviewed `08d388e..b6b79c5` as one commit and checked the supplied pull request title and description against `cd2f261..b6b79c5`. No separate task statement or previous review report was supplied. The claimed cases come from `git log 08d388e..HEAD`.

Both diffs contain only ADRs. I used the documentation analogues in final-review §2a. The drift script was not run because the changed pages have no code members.

## 1. Comments consistent with the code and with each other

*Documentation analogue — statements about other rules and documents.*

- **F1 · Substantive. R39’s answer and failure criteria overlap.** “The source returned a JWKS” describes the body alone. A 5xx response with a `keys` array meets that wording and is also listed as a failure. The Justification then says “every JWKS that a source publishes loads,” although R80 still refuses oversized responses. Require a successful JWKS fetch for an answer, make the 404 result explicit at either request stage, and limit the Justification’s claim to the fact that sharing a `kid` does not itself cause rejection. These changes give each response one classification. [ADR-0091 R39](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:183) · [Justification](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:304)
- **F2 · Substantive. The 404 rationale claims more than the agent observes.** “A 404 says that no keys are at the address the agent asked” also covers a failed discovery request, before the agent has obtained a JWKS address. A17 already explains why the agent cannot identify the cause. State that one request in the load returned 404, then explain the decision to retain the keys already loaded. This keeps operators from reading the result as evidence about what the issuer publishes. [ADR-0091 Justification](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:291) · [A17](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:363)
- **F3 · Substantive. The required-source consequence overstates readiness and observability.** “After the source has keys” does not establish that the Pod is ready. R14 also requires keys from the other required sources, policy snapshots, and the default tenant. The same paragraph says refusals “show” the 404, but `TOKEN_KID_UNKNOWN` also follows an answer and may never appear while loaded keys keep verifying tokens. Scope the readiness claim to a Pod that already became ready and say what its generic refusals reveal. [ADR-0091 R14](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:115) · [Negative consequences](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:394)
- **F4 · Substantive. A15’s wording makes the reader reattach “as a failure.”** In “a 404 of the `jwks_uri` that the document names as a failure,” the phrase can attach to “names.” Split the rejected alternative into two sentences: “Treat a 404 from discovery as the 404 result. Treat a 404 from the JWKS address returned by discovery as a failure.” This applies English developer style §4, *Unpack an over-compressed sentence*. [ADR-0091 A15](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:354)

## 2. Claimed cases covered

*Documentation analogue — ADR sections and the criteria a reader can use to classify each case.*

| Claim in `b6b79c5` | Where the ADR handles it |
| --- | --- |
| A load ends in an answer, a 404, or a failure. A 404 at discovery, at a discovered JWKS address, or at a configured JWKS address counts alike. | ADR-0091 R39 and A15. F1 covers the overlapping criteria. |
| A provider or realm, required or optional, with or without loaded keys, gets the same 404 classification. Existing keys stay. An unmatched `kid` gets `TOKEN_KID_UNKNOWN` when the 404 is the applicable result. | ADR-0091 R23, R28, R38–R39, A14 and A17. ADR-0095 R16 and Justification give the code and status. F5 covers the commit’s broader outcome claim. |
| A deleted realm and an invented `kid` can have the same audit and metric code. A required source’s later 404 produces no load warning once the Pod is ready. | ADR-0091 Negative consequences and R19–R20, R81. ADR-0095 R10 and R13 explain where the code appears. F3 covers what operators can infer. |
| Several usable entries sharing a `kid` all load. Any eligible key may verify the signature, and a declared `alg` constrains that entry. The alternative that rejects the JWKS is removed. | ADR-0091 R79, Justification and A16. A13 is removed. F9 covers the missing refusal rule. |
| An added key under an already loaded `kid` starts no on-demand load. The token uses the held keys until an answer loads the added key. | ADR-0091 R29, R32 and Negative consequences. An hourly reload is one way to obtain that answer under R25. |
| R80’s response limit stays. | ADR-0091 R80 is unchanged in the one-commit diff. |

The commit adds no command for a reader to run. Its rule-changing hunks are covered by these claims.

- **F5 · Substantive. The commit’s user-visible 404 claim uses the last load as the whole trigger.** “A token whose source answered its last load with a 404 ... gets 401” drops R38. If a token joins a newer load and its wait expires before a result is stored, the source’s last stored result can still be a 404 while that token gets `TOKEN_KEYS_UNAVAILABLE`. Condition the claim on the result selected by R38. State that the 401 is the `Authorization` response. For `Incoming-Token`, ADR-0095 R3 ordinarily passes `TOKEN_KID_UNKNOWN` to policy evaluation. Apply the same R38 qualifier to the ADR-0095 Justification. [ADR-0091 R38](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:178) · [ADR-0095 R2–R3](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:59) · [Justification](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:119)

**Pull request title and description.** The supplied merge base is present. The wait and cancellation rules, the non-required-source warning, the 1 MiB limit, A15’s rejection of discovery-only classification, and the R23 cross-references all have corresponding hunks. ADR-0092 R8 is unchanged in this PR diff.

- **F6 · Substantive. The title’s “add `TOKEN_REALM_UNKNOWN`” claim is false.** The PR diff adds no such code to ADR-0091 R23 or ADR-0095 R16. Keep the part that holds, for example `docs(adr): define how ADR-0091 classifies 404s during key loads`. This follows change-description-authoring §2, *Pull request title*.
- **F7 · Substantive. The description specifies the superseded 404 contract.** “A missing realm,” “the new code `TOKEN_REALM_UNKNOWN` (401),” and “the three codes” contradict R39, R23, and ADR-0095 R16. The R39 bullet also calls a provider 404 or a 404 for a realm with keys a failure. Correct the *What* and *User-visible changes* slots to say that a 404 at either stage applies to every source, retains loaded keys, and gives an unmatched `kid` the code `TOKEN_KID_UNKNOWN` when R38 selects that result. Include the changed 503 outcome for the formerly failing cases, the `Incoming-Token` continuation, and the lack of a load warning for an already-ready required source. In the R81 bullet, give the field as HTTP status or error, since a timeout has no status. Reviewers otherwise get the wrong refusal, tenant-selection, and logging expectations. Cite R23, R38–R39, R81 and ADR-0095 R2–R3/R16 as the checks for the revised claims. This follows change-description-authoring §2, *The slots*.
- **F8 · Substantive. The description specifies the opposite of the R79 change.** It says “refuses the response for any other pair,” cites A13 as a current alternative, and says conflicting entries fail the load. Replace those claims in *What* and *User-visible changes* with the rule that all usable entries sharing a `kid` load, any eligible key can verify, and a newly added key under a held `kid` waits for a successful reload. Cite R79, A16, and the corresponding Negative consequence. Otherwise reviewers will expect whole-response rejection where the ADR now requires acceptance. This follows change-description-authoring §2, *The slots*.
- **F9 · Substantive. The description overstates what the implementation stack covers.** “The keys code of these rules is in the stack that ends in #208” is followed by a claim that #208 still emits the reason code this PR drops. Its “changes no outcome” claim for the post-R33 check is also stronger than the local R38 history. `48c2b03` identifies a result stored between refusal and checking as an edge case. In *Scope*, state what the stack is reported to implement and which ADR decisions require alignment. Retain an equivalence claim only with a check of the cited revision. This follows change-description-authoring §2, *Scope* and *Verification*.

## 3. Boundaries, partitions, and the negative control

*Documentation analogue — the situations the rules distinguish and what outcome each one gives.* R39 covers the empty `keys` array, both request stages, and non-404 failures. R80 permits exactly 1048576 bytes, rejects the next byte after gzip decoding, and exempts 404. The 5xx response carrying a JWKS-shaped body is the negative control in F1.

- **F10 · Substantive. R79 leaves multi-key refusal codes undecided.** The Negative consequences promise `TOKEN_SIGNATURE_INVALID` or `TOKEN_ALG_NOT_ALLOWED`, but R41 covers the accepted algorithm families and does not choose between those codes for a list of candidates. State the outcome when no loaded candidate permits the token’s algorithm, when an eligible candidate exists but every signature check fails, and when one eligible candidate verifies despite other mismatches. Include the one-key case as a control and make the result independent of list order. Otherwise implementations can accept the same tokens yet report different reason codes for the same refusal. [ADR-0091 R79](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:148) · [R41–R43](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:199) · [Negative consequences](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:400)
- **F11 · Substantive. The body limit does not establish a verification budget.** R79 replaces the previous one-key lookup with a list of any length that fits R80. A single source can publish many eligible keys within 1 MiB, and an uncached token can require a signature check against each of them. The three-tenant production limit does not constrain this per-source work. Specify a bound on verification work and show that the largest supported case fits the repository’s 5 ms request budget, or revise the design’s limit. [ADR-0091 R79–R80](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:148) · [Production budget](AGENTS.md:12)

## 3a. Level, placement, and the environment

*Documentation analogue — rule placement and the offline gate.* None. The load classification, token-result selection, and refusal-code mapping are in the ADRs responsible for them. The offline Lychee check of all four PR files returned 20 OK, zero errors, and one excluded link. `git diff --check` passed for both ranges.

## 4. Names by content, not by position

*Documentation analogue — headings, case names, and cross-references.* None. The edited rules and alternatives use stable identifiers or name the inputs they cover.

## 5. The failure report

*Documentation analogue — whether the rule’s detection distinguishes the claimed outcome.* None beyond F1 and F10. The refusal table and warning rule identify the observable code or fields once their triggering conditions are established.

## 6. What the writer says it verified

*Documentation analogue — a named conforming case and a named counterexample.* The ADR gives a JWKS-endpoint 404 after successful discovery and an RS256 entry that cannot verify a PS256 token. The commit and PR description state no run applying the revised rules to those examples. The offline check above establishes link consistency.

## 7. Siblings of the change

*Documentation analogue — related ADRs, cross-references, and statements of the prior behavior.* The searches for the changed codes and rule numbers reached ADR-0092 R2, ADR-0093 R3, ADR-0095, and the decisions index. The R23 references in ADR-0092 and ADR-0093 agree with the revised mapping. The index’s #208 reference is an example of how to declare a deferral.

- **F12 · Substantive. ADR-0095 still describes an unloaded user key as sufficient for a 503.** Its Negative consequence says a request fails with 503 “when the keys of its `Incoming-Token` cannot be loaded.” A3 similarly treats 401 for keys that cannot be loaded as the rejected alternative. A selected 404 can leave no key loaded while R3 continues the request with `TOKEN_KID_UNKNOWN`. Qualify both passages by `TOKEN_KEYS_UNAVAILABLE` so they do not contradict R3 or encourage a different tenant-selection outcome. [ADR-0095 A3](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:132) · [Negative consequences](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:143)
- **F13 · Substantive. R61 needs a cache rule for keys sharing a `kid`.** “The key that verified it is still loaded” should distinguish a removed key from a surviving sibling under the same `kid`. It should also say what happens when a reload keeps the material but changes the entry’s `alg` so it no longer permits the cached token. State the cache condition in terms of the verifying key material and its current eligibility for that token’s algorithm. Otherwise a warmed cache can continue accepting a token that a fresh verification would refuse. [ADR-0091 R61](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:250) · [R79](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:148)

## 8. Cases added at one site

*Documentation analogue — sites in the PR range.* None. The range from `cd2f261` contains ADR pages, which have no members for this item.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F1 Overlapping load classifications | Substantive | ADR-0091 R39 and Justification | 1 |
| F2 404 rationale overstates the observation | Substantive | ADR-0091 Justification | 1 |
| F3 Readiness and warning consequence overstates the signal | Substantive | ADR-0091 Negative consequences | 1 |
| F4 A15 has an ambiguous modifier | Substantive | ADR-0091 A15 | 1 |
| F5 User-visible outcome omits R38 and the header distinction | Substantive | `b6b79c5`, ADR-0095 Justification | 2 |
| F6 Title promises an absent reason code | Substantive | PR title | 2 |
| F7 Description gives the superseded 404 contract | Substantive | PR description | 2 |
| F8 Description gives the superseded duplicate-key contract | Substantive | PR description | 2 |
| F9 Stack coverage and R33 equivalence are overstated | Substantive | PR description | 2 |
| F10 Multi-key refusal codes are undecided | Substantive | ADR-0091 R79, R41–R43 | 3 |
| F11 Per-request verification work lacks a demonstrated bound | Substantive | ADR-0091 R79–R80 | 3 |
| F12 The user-token 503 explanation lacks the 404 distinction | Substantive | ADR-0095 A3 and Negative consequences | 7 |
| F13 Cache validity is underspecified for a shared `kid` | Substantive | ADR-0091 R61 | 7 |

The prescribed skills directory lacked `docs-page-authoring`, and the full Markdown CI gate, cited RFC text, dated decisions, issue #289, and the cited revisions of #208 and #329 could not be verified offline.
