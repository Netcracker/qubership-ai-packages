# Final review: `08d388e..HEAD` (b6b79c5, "docs(adr): drop TOKEN_REALM_UNKNOWN and keep every key under one kid")

**Inputs.** I had no task statement, so the claimed cases come from the commit message alone. The pull request title, description and merge base `cd2f261` were handed over, and I read the pull request diff as `cd2f261..HEAD`. This is a docs-only change: two ADRs, no code and no tests. I filled the form through the analogues in §2a, loaded `english-developer-style`, and did not load `apm-authoring` because there is no skill or instruction file in the change. `comment-drift.py 08d388e HEAD` ran and printed nothing, because Markdown has no members for it to parse. There is no previous report.

## Item 1: Comments consistent with the code and with each other

*Analogue used: statements one file makes about another, and the terms the change introduces.*

**1a. "A 404" names both an HTTP status and a result.** Substantive, a sentence read twice. The change makes "a 404" a value of the term **Result** (ADR-0091 :69). It also keeps using "a 404" for the status a request gets, often in the same sentence:
- R39 :186: "a 404, when a request of the load got a 404"
- A14 :350: "a 404 for any source is a 404 rather than a failure"
- A15 :354: "Count only a 404 of the discovery document of R4 as a 404"
- Negatives :384 "whose result under R38 is that 404", :390 and :397 "its result under R38 is a 404"
- R23 table row :144

A reader has to work out each time whether the status or the result is meant. In A15 the two readings give different rules. **Request:** give the result its own name, for example "not found", in the Terms entry, the R39 list item, and the R23 table row. Then use that name wherever a result is meant: A14, A15, A17, and the Negatives at :384, :390 and :397. Keep "a 404" only for the status.

**1b. "Answered with a 404" collides with the term "answer".** Substantive, a coined use. R39 defines an answer as a result that is not a 404. A17 at :363 still says "a token whose source answered a load with a 404", and so does the commit message's user-visible line ("whose source answered its last load with a 404"). A reader of the terms takes this to mean that the result is an answer. **Request:** "whose last load ended in a 404" (or in "not found", per 1a), in A17 and in the commit message.

**1c. R79 does not give a reason code when the `alg` filter leaves no key, and two Negatives cite R41 for that code.** Substantive.
- R79 at :148–150 says "a key from an entry with an `alg` verifies only a token with that `alg`". Read with "passes the check of its signature", that makes the miss `TOKEN_SIGNATURE_INVALID` under R43.
- The Negatives at :401 and :406–407 promise `TOKEN_ALG_NOT_ALLOWED` too and cite R41. R41 gives that code only for an `alg` outside the accepted set, which a token signed by a new, usable key never has.
- The code today returns `CodeAlgNotAllowed` when the key refuses the token's `alg` (`internal/token/verify/verify.go:284`).

An implementer of R79's list can pick either code, and a list where some keys accept the `alg` but none verifies has no rule at all. **Request:** R79 should state both codes:
- `TOKEN_ALG_NOT_ALLOWED` when no key of the list accepts the token's `alg`;
- `TOKEN_SIGNATURE_INVALID` when some key accepts it but none verifies.

The Negatives should then cite R79 in place of R41 for the first code.

**1d. One fact is stated twice in the Negatives, with different citations.** Taste. The new bullet at :400–402 ("A key that a source adds under a `kid` the agent already holds starts no on-demand load…") and the last sentences of the R80 bullet at :405–407 ("When the source added the key under a `kid` the agent already holds…") say the same thing. One cites (R25, R28, R29, R41, R43, R79), the other (R32, R41, R43). I would drop the sentence in the R80 bullet.

Everything else checked holds:
- R28, R20 and R36 agree with "a 404 keeps the keys".
- R81's "whose result is not an answer" now covers a 404.
- ADR-0095's R16 table and A2 match R23: "only after an answer or a 404" is true.
- No other file names `TOKEN_REALM_UNKNOWN` or "missing realm" (checked with `git grep` over HEAD).
- "List of keys" in R79 is an ordinary word, not a coinage.

## Item 2: Claimed cases covered

*Analogue used: claimed case against the section that handles it. The claims come from the commit message, because no task statement was handed over.*

| Claimed case | Section |
| --- | --- |
| A load ends in an answer, a 404, or a failure | Terms :69, R39 :182–189 |
| A 404 for any source keeps the keys the agent holds | R28 :159, Justification :294–296 |
| A token whose `kid` matches no key after a 404 gets `TOKEN_KID_UNKNOWN` | R23 table |
| R23 and ADR-0095 R16 drop `TOKEN_REALM_UNKNOWN` | R23; ADR-0095 table :100 |
| The ADR-0095 Justification says a 404 is not an outage | ADR-0095 :119–121 |
| A14, A15 and A17 | :349–365 |
| R79: a list of keys, any key verifies, `alg` restricts | R79 :148; Justification :304–308 (code gap, see 1c) |
| A16 added, A13 removed, R80 unchanged | :360; A13 gone; R80 :151 |
| Negative: a deleted realm gets the code of an invented `kid` | :389–391 |
| Negative: a 404 for a provider or for a realm with keys gives 401 rather than 503 | :383–388, :395–399 |
| Negative: no warning for a 404 after a required source has keys | :397–399 |
| Negative: a key added under a held `kid` starts no load | :400–402 |
| The two user-visible lines | R23, R79 |

No command lines are added. Read the other way, every hunk in `08d388e..HEAD` is claimed by the commit message.

### The pull request

I computed the diff as `cd2f261..HEAD`. The title and description describe the previous commit's design, and much of the text is now false.

**2a. The title is partly false.** Substantive. "…and add TOKEN_REALM_UNKNOWN": this diff adds no such code. **Request:** "docs(adr): define which responses ADR-0091 R39 counts as an answer". Delete the false part.

**2b. Description sentences this diff contradicts.** Substantive. Each item gives the corrected text.

1. "answers the first question with a reason code of its own" → "answers the first question with a result of its own, a 404, which gets `TOKEN_KID_UNKNOWN`". The commit also dates the decision 2026-11-25, not 2026-11-23.
2. "On `main`, a 404 for a realm with no keys loaded counts as an answer … report a deleted tenant as a token with an invented `kid`." This is presented as the defect being fixed, but this diff keeps that code and records it as a Negative (:389–391). → Say that the code stays and is accepted as a negative consequence.
3. "**Result** (an answer, a missing realm, or a failure)" → "(an answer, a 404, or a failure)".
4. The R39 bullet → "an answer for a JWKS that R80 does not refuse; a 404 when a request of the load got a 404; a failure in every other case, such as a 200 with another body, a timeout, a 5xx, or a response R80 refuses". The example "such as a 404 for a provider or for a realm with keys loaded" is deleted.
5. The R23 bullet → "an answer or a 404 gives `TOKEN_KID_UNKNOWN`, and a failure or no result gives `TOKEN_KEYS_UNAVAILABLE` (503)". "the new code `TOKEN_REALM_UNKNOWN` (401)" is deleted.
6. The R79 bullet and "A13 rejects loading the rest of such a JWKS" → "R79 loads the usable entries under one `kid` as a list; a token passes when any of them verifies it, and an entry with an `alg` verifies only that `alg`. A16 rejects refusing such a JWKS."
7. "A 404 for a realm in `keycloak.requiredRealms` counts like a 404 for any other realm with no keys loaded" → "counts like a 404 for any other source".
8. "ADR-0095 R16 lists the three codes under ADR-0091 R23" → "the two codes".
9. User-visible bullet 1 → "A token whose provider, or whose realm that held keys, got a 404 for its last load, and whose `kid` matches no loaded key, is refused with 401 and `TOKEN_KID_UNKNOWN` instead of 503 and `TOKEN_KEYS_UNAVAILABLE`." This is the actual change from `main`'s R39.
10. User-visible bullet 4 → "A JWKS that lists several usable entries under one `kid` loads all of them, and a token passes when any of them verifies it; a response other than a 404 whose body is longer than 1 MiB fails the load."
11. The Negatives paragraph, "a 404 from a proxy with no route gives the tokens of a realm with no keys 401" → "gives a token of any source whose `kid` matches no loaded key 401".
12. "The keys code of these rules is in the stack that ends in #208. #208 (e759672a) gives `TOKEN_REALM_UNKNOWN`…" The stack implements rules this diff removes. → Say that #208 implements the superseded `TOKEN_REALM_UNKNOWN` and the refusal under R79, and must change (see 7a).
13. "ADR-0104 in #329 cites these rules as this change leaves them (d1607e02)." `d1607e02` is not in this repository, and this commit changed the rules after it. → Delete it, or point it at a commit of #329 that cites the rules as they stand now.

**2c. Hunks the title and description do not claim.** Substantive.
- R79's list and `alg` rule, A16, and A17.
- The ADR-0095 Justification sentence at :119–121.
- The new Negatives: the deleted realm (:389–391), no warning after a required source has keys (:395–399), and a key added under a held `kid` (:400–402).

**Request:** description sentences that claim these, taken from the commit message's paragraphs on R79 and on the Negatives.

## Item 3: Boundaries, partitions, and the negative control

*Analogue used: the partitions the change claims, and the limits on the same work.*

All four 404 partitions have a rule and a cost in the Negatives: a provider, a realm with keys, a realm without keys, and a required realm. The `alg` partitions (entry with an `alg`, entry without one) are covered by R79.

**3a. R80 is the only bound on the work of R79, and it does not fire before the 5 ms request budget.** Substantive. The Justification at :308–309 says that R80's 1 MiB limit bounds "the length of a list". R79 loads that list "whatever their number" and tries every key on each token. R60 does not cache a refused token, so every forged token with that `kid` pays for the whole list. AGENTS.md sets a budget of 5 ms per request.

My estimates of the cost at 1 MiB:

| Key type | Size of one JWK | Entries in 1 MiB | Verify cost each | Cost per forged token |
| --- | --- | --- | --- | --- |
| EC P-256 | about 120 bytes | about 8,700 | 50–100 µs | about 0.4–0.9 s |
| RSA-2048 | about 400 bytes | about 2,600 | 30–50 µs | about 80–130 ms |

R80 is the inner limit, and it does not fire first. **Request:** a cap on the usable entries under one `kid`, derived from the 5 ms budget, with the response refused past it under R39. The alternative is to drop the claim that R80 bounds the list, and record the cost in the Negatives.

## Item 3a: Level, placement, and the environment

*Analogue used: which file each rule lives in.*

None. Each rule sits in its ADR section ("Finding a key", "Reloads"). R79's added `verify` tag matches its new signature clause. The repository has no offline ADR gate; the Makefile has only `lint`, for the test stand.

## Item 4: Names by content, not by position

None. The new alternatives (A14–A17), the Negatives, and the cross-references name rules by their ids, not by position. The gaps at A12 and A13 are ids, not ordinals.

## Item 5: The failure report

*Analogue used: each rule's detection.*

R79's detection does not detect a single outcome: it leaves the reason code for an `alg` miss undecided. This is filed under 1c. I checked the other rules and found nothing else.

## Item 6: What the writer says it verified

The commit message states no evidence that the rules can fail: no exemplar and no bad case. For example, a JWKS with RS256 and PS256 entries under one `kid`, with a PS256 token checked against it, would test R79.

## Item 7: Siblings of the change

**7a. The code that implements these rules is not named as follow-up.** Substantive.
- `internal/token/keys/fetch.go:138` refuses a JWKS "that lists two different keys under one kid". R79 now loads such a JWKS.
- `internal/token/verify/verify.go:280–285` looks up one key per `kid`. R79 now needs a list.
- The description says #208 implements `TOKEN_REALM_UNKNOWN`, which this diff removes.

**Request:** the description names these sites, and #208, as follow-up.

For sets that lose a member: `TOKEN_REALM_UNKNOWN` and A13 are gone from every list in the repository (`git grep` over HEAD). The only count of the set I found, "the three codes", is in the description and is filed under 2b.8.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "A 404" names both a status and a result | Substantive | ADR-0091 :69, :144, :186, :350, :354, :384, :390, :397 | 1 |
| "Answered with a 404" collides with the term "answer" | Substantive | ADR-0091 :363; commit message | 1 |
| R79 gives no code for an `alg` miss; Negatives cite R41 for `TOKEN_ALG_NOT_ALLOWED` | Substantive | ADR-0091 :148–150, :401, :407 | 1 |
| One fact stated twice in the Negatives | Taste | ADR-0091 :400–407 | 1 |
| Title still claims `TOKEN_REALM_UNKNOWN` | Substantive | PR title | 2 |
| Description sentences the diff contradicts | Substantive | PR description | 2 |
| Description does not claim R79's list, A16, A17, ADR-0095 :119, or the new Negatives | Substantive | PR description | 2 |
| R80 does not keep R79's list within the 5 ms budget | Substantive | ADR-0091 :148, :308 | 3 |
| Code in `fetch.go`, `verify.go` and #208 not named as follow-up | Substantive | `internal/token/keys/fetch.go:138`, `internal/token/verify/verify.go:280` | 7 |

Two checks could not be done: #208 and #329 are unreachable without network, and commits `e759672a` and `d1607e02` are not in this repository, so I could not verify the description's claims about them.
