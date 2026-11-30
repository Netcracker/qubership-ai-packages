I reviewed `08d388e..HEAD`, a single docs-only commit that changes ADR-0091 and ADR-0095, using the final-review form for a change with no code. There was no task statement, so the claimed cases come from the commit message alone. The PR title, description and merge base `cd2f261` were all provided, and the PR diff `cd2f261..HEAD` exists locally.

The biggest problem is the PR description. It still describes the previous design: `TOKEN_REALM_UNKNOWN`, a "missing realm" result, R79 refusing duplicate `kid` entries, and A13. This commit removes all of that. The ADR text also has two false statements, one undefined case and one limit question.

## Item 1: comments consistent with the code and with each other

Analogue used: the statements the changed ADRs make about their own rules, other ADRs and RFC 7517. Skills loaded: `english-developer-style`. `docs-page-authoring` is not among the four provided skills, so no authoring skill was applied. The drift script ran and printed nothing, because the change contains only Markdown.

- **`R79` leaves one outcome undefined, and the Negatives fill it with a rule that doesn't apply** (ADR-0091 `:148-150`, with the Negatives at `:401` and `:407`).
  - R79 says "a key from an entry with an `alg` verifies only a token with that `alg`". It doesn't say what code a token gets when no key under its `kid` has a matching `alg`.
  - The Negatives say such a token gets "`TOKEN_SIGNATURE_INVALID` or `TOKEN_ALG_NOT_ALLOWED`" and cite R41. But R41 (`:199-200`) gives `TOKEN_ALG_NOT_ALLOWED` only to HMAC, `none` and algorithms outside the allowed list.
  - An implementer of a PS256 token checked against keys listed for RS256 can't tell which code is meant.
  - **Request:** add a sentence to R79 that names the code for that case. Then make `:401` and `:407` cite that rule instead of R41, or drop the code they don't produce.
- **The Justification overstates what loads** (ADR-0091 `:305`). "so every JWKS that a source publishes loads" is false: R80 refuses a JWKS over 1 MiB, and R24 and R42 drop some entries.
  - **Request:** "so a JWKS does not fail to load because of the entries it lists under one `kid`, and the order of its entries decides nothing (R79)."
  - Under the style skill's §4 rule *Keep a truth condition in the sentence it limits*, this is a false sentence.
- **A clause spliced into a reason** (ADR-0091 `:288-289`). The sentence reads "because a 503 after an answer would report an outage that did not happen, and R23 gives a 404 the code of an answer". The second clause restates R23; it isn't a second reason. This matches the style skill's §4 shape "a new fact spliced into a sentence that already worked".
  - **Request:** "because a 503 after an answer or a 404 would report an outage that did not happen (R23, R38, R39)."
- **Terms:** no coined terms. "Result", "Last result" and the result "a 404" are all defined in the Terms section (`:69-71`) before any rule uses them.

## Item 2: claimed cases covered

Analogue used: for each claim in the commit message, the section that handles it.

| Claim in the commit message | Where it is handled |
| --- | --- |
| A load ends in an answer, a 404, or a failure | Terms `:69`, R39 |
| A 404 for any source keeps the keys | R28, Justification `:297-299` |
| A token after a 404 gets `TOKEN_KID_UNKNOWN` | R23 table |
| R23 and the ADR-0095 R16 table drop `TOKEN_REALM_UNKNOWN` | Both done; the code appears nowhere in the repository outside `policies/` |
| ADR-0095 says a 404 doesn't count as an outage | ADR-0095 Justification |
| A14, A15, A17 | `:349`, `:354`, `:363` |
| R79 loads a list, any key may verify, `alg` restricts | R79 (with the gap in item 1) |
| A16 added, A13 removed, R80 unchanged | All done |
| Negative cost: a deleted realm's token gets the invented-`kid` code | `:388` |
| Negative cost: no warning for a required source with keys | `:395-399` |
| Negative cost: a key added under a held `kid` starts no load | `:400` |
| **Negative cost: a 404 for a provider or for a realm with keys loaded gives 401 rather than 503** | **Not stated** (finding below) |

- **One claimed cost isn't in the Negatives.** The bullet at `:381` covers only "a 404 that something other than the server of the keys sends". A provider whose `jwksUri` is wrong on its own server, which the Justification calls the most likely cause (`:301`), also gives 401 instead of 503, and no Negative says so.
  - **Request:** widen `:381` to "A 404 for any source, whether a proxy with no route or a wrong `issuer` or `jwksUri` sends it, gives …", or add a bullet for the provider case.

**The pull request text.** This change makes the following sentences false. I read them against `cd2f261..HEAD`.

- **Title.** "and add TOKEN_REALM_UNKNOWN" is false, and R39 no longer counts a 404 as an answer. **Request:** "docs(adr): define which result a key load ends with in ADR-0091 R39".
- **Opening paragraph.** "answers the first question with a reason code of its own" is false. **Request:** "answers the first question: a 404 gets the code of an answer, `TOKEN_KID_UNKNOWN` (decision of 2026-11-25)."
- **"Result (an answer, a missing realm, or a failure)"** should read "(an answer, a 404, or a failure)".
- **The R39 bullet** should read: "an answer for a JWKS that R80 doesn't refuse; a 404 when any request of the load got a 404; a failure in every other case. The agent does not read the body of a 404."
- **The R23 bullet** should read: "an answer or a 404 gives `TOKEN_KID_UNKNOWN`, and a failure or no result gives `TOKEN_KEYS_UNAVAILABLE` (503)."
- **The R79 bullet** should read: "R79 loads the usable entries under one `kid` as a list. A token passes when any key of the list verifies it, and an entry with an `alg` verifies only a token of that `alg`. A16 rejects refusing such a JWKS."
- **"counts like a 404 for any other realm with no keys loaded, as on `main`"** should read "counts like a 404 for any other source".
- **"ADR-0095 R16 lists the three codes"** should read "the two codes".
- **User-visible changes, bullet 1** should read: "A token whose source got a 404 for its last load (a provider, or a realm with keys loaded) and whose `kid` matches no loaded key gets 401 `TOKEN_KID_UNKNOWN` instead of 503 `TOKEN_KEYS_UNAVAILABLE`."
- **User-visible changes, bullet 4.** The duplicate-`kid` half is false. **Request:** "A JWKS that lists several usable keys under one `kid` loads all of them, and a token passes when any of them verifies it." Keep the 1 MiB half.
- **Negative consequences paragraph.** "gives the tokens of a realm with no keys 401" should read "gives a token of any source whose `kid` matches no loaded key 401". The required-realm sentence should read "a required source whose `kid` matches no loaded key and whose last load got a 404".
- **"#208 (e759672a) gives `TOKEN_REALM_UNKNOWN` for a missing realm"** now describes code that contradicts A17 (see item 7).

## Item 3: boundaries, partitions, and the negative control

- **Partitions:** the three results of R39 each have a row in R23 and a Negative. The negative controls are the rejected alternatives A14 to A17. Nothing to report there.
- **The 1 MiB limit is now the only bound on keys per `kid`, and it doesn't keep a request inside its budget** (ADR-0091 R79 `:148`, R80, and the Justification at `:308-309`, which says 1 MiB bounds "the length of a list").
  - At the base of this commit, R79 allowed at most one key per `kid`.
  - The other limit on the same work is the 5 ms request budget in the repository instructions.
  - A 1 MiB JWKS can list about 2,500 RSA keys or about 10,000 Ed25519 keys under one `kid`.
  - A token that names that `kid` with a bad signature tries every key in the list. That costs roughly 50–600 ms of signature checks per request, and it repeats on every request because R60 doesn't cache refused tokens.
  - So the 1 MiB limit doesn't fire before the budget.
  - **Request:** a limit on usable keys per `kid`, derived from the 5 ms budget, plus what a load does past it. Alternatively, a Negative that accepts the cost.
  - Caveat: the list length is set by the configured key server, not by a caller or a policy information point (PIP). The rule that a count needs "a bound at any size" therefore doesn't strictly apply. The finding rests on the form's rule about limits.

## Item 3a: level, placement, and the environment

None. The rules sit under their topic sections with layer tags (R79 is now tagged `keys`, `verify`). Removed numbers are not reused, as `docs/decisions/README.md:11` requires. `markdownlint-cli2` with the repository config reports 0 issues on both files.

## Item 4: names by content, not by position

None. I checked the cross-references (R- and A- identifiers, "the two" at `:298`, which refers to the Keycloak and the proxy named in the previous sentence).

## Item 5: the failure report

None. An ADR has no checklist, and each rule names the code its failure gets, apart from the R79 gap in item 1.

## Item 6: what the writer says it verified

None stated. The commit cites the architect's decision of 2026-11-25. It names no worked example that the new rules pass and the old ones fail, such as the deleted realm, the duplicate `kid`, or the proxy 404.

## Item 7: siblings of the change

- **ADR siblings:** ADR-0092 R2, ADR-0093 R3, and ADR-0095 (its table, A2 and the Justification) all cite R23 consistently. `TOKEN_REALM_UNKNOWN` appears nowhere in the repository outside `policies/`.
- **The implementation in #208 is now out of step with this change.**
  - The description says the stack ending in #208 (e759672a) carries the keys code and gives `TOKEN_REALM_UNKNOWN`. That commit is not in this repository, so I couldn't read it.
  - By the description's own account, #208 implements a code that this commit removes and A17 rejects. By the same account, it presumably also refuses a JWKS with duplicate `kid` entries, which A16 rejects.
  - **Request:** name in the description, as follow-up, the change #208 now needs: drop `TOKEN_REALM_UNKNOWN`, treat every 404 as a 404 result, and load lists of keys per `kid`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| PR title and description still describe `TOKEN_REALM_UNKNOWN`, the missing-realm result, R79 refusing duplicates, A13 and "three codes" | Substantive | PR title and description | 2 |
| R79 doesn't define the code for a token whose `alg` matches no key under its `kid`; the Negatives cite R41 for it | Substantive | ADR-0091 `:148`, `:401`, `:407` | 1 |
| "every JWKS that a source publishes loads" contradicts R80, R24 and R42 | Substantive | ADR-0091 `:305` | 1 |
| A restatement of R23 spliced into a reason clause | Substantive | ADR-0091 `:289` | 1 |
| Claimed Negative (a 404 for a provider gives 401) is missing; `:381` covers only a 404 sent by something other than the key server | Substantive | ADR-0091 `:381` | 2 |
| Keys per `kid` bounded only by 1 MiB, far past the 5 ms request budget | Substantive | ADR-0091 `:148`, `:308` | 3 |
| #208 implements the removed code and the rejected refusal; no follow-up is named | Substantive | PR description | 7 |

I couldn't check the commits e759672a and d1607e02 cited in the description: neither is in this repository and there is no network.
