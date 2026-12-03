I've finished reading the change, so here is the review.

# Final review: `08d388e..HEAD` (b6b79c5, "docs(adr): drop TOKEN_REALM_UNKNOWN and keep every key under one kid")

**Inputs.** There was no task statement, so the claimed cases come from the commit message alone. I read the pull request title and description as the caller gave them. I computed the pull request diff from the merge base `cd2f261` to `HEAD`.

The change has no code. It edits two ADR pages: ADR-0091 and ADR-0095. Each item below therefore uses the docs-page analogue from §2a. `comment-drift.py 08d388e HEAD` printed nothing, because it does not parse Markdown. `docs-page-authoring` is not among the four skills I was given, so I loaded only `english-developer-style`. `apm-authoring` covers skills and instruction files, not ADR pages. No previous report exists.

## Item 1: comments consistent with the code and with each other

*Analogue: every statement the changed pages make about their own rules, about the other ADRs, and about RFC 7517.*

I checked the following, and they hold:
- Every R and A number cited in the changed text.
- No document in the repository still names `TOKEN_REALM_UNKNOWN`, "missing realm", or A13 (`git grep` at `HEAD`).
- RFC 7517 §4.5 does give keys of different `kty` as the example of a shared `kid`, and §4.4 does define `alg` as the algorithm the key is meant for.
- ADR-0095 now reads consistently: the R16 table, the Justification, and A2.

Findings:

**1a. The result "a 404" shares its name with the HTTP status, so some sentences read as tautologies (substantive, a dense sentence and a term).**
- At `adr-0091:350`, "under which a 404 for any source is a 404 rather than a failure" has to be read twice: the first "404" is the response and the second is the result.
- The same overlap appears at:
  - `:69` (Terms)
  - `:144` (R23 table)
  - `:186` (R39 item 2, "a 404, when a request of the load got a 404")
  - `:289` ("R23 gives a 404 the code of an answer")
  - `:354` (A15, "Count only a 404 of the discovery document … as a 404")
  - `:382`, `:389`, `:394` ("whose result under R38 is that 404")
  - `adr-0095:131` ("after an answer or a 404")
- **Request:** give the result a name of its own that this change defines in Terms, for example **not found**. R39 item 2 would then read "not found, when a request of the load got a 404". A14 would read "a 404 for any source ends the load in not found rather than in a failure". Every place above that names the result would use the same word.

**1b. `adr-0091:305` says "so every JWKS that a source publishes loads" (substantive, a false statement).**
- R80 refuses a JWKS response longer than 1 MiB, and the next sentence of the same paragraph cites that limit.
- **Request:** "so every JWKS that R80 does not refuse loads, and the order of its entries decides nothing".

**Not findings:**
- R20 (`:131`), R28 (`:159`), and R36 still say "a reload that fails". Under the new Terms, a 404 is not a failure. The outcome does not change, though: R28's second sentence keeps the keys on any result other than an answer, and R14 depends only on holding a usable key.
- No coinage remains once 1a is fixed. "Server of the keys" (`:381`) appears only once.

## Item 2: claimed cases covered

*Analogue: each claim of the commit message, matched to the section that makes it true.*

| Claim | Section |
| --- | --- |
| A load ends in an answer, a 404, or a failure | Terms `:69`, R39 `:183-190` |
| A 404 for any source keeps the held keys | R28 `:159-160` (second sentence), Justification `:293-295` |
| A `kid` that matches no loaded key after a 404 gets `TOKEN_KID_UNKNOWN` | R23 `:144` |
| `TOKEN_REALM_UNKNOWN` removed from R23 and the ADR-0095 R16 table | `:141-145`; `adr-0095:98-110` |
| ADR-0095 Justification: a 404 is not an outage | `adr-0095:119-121` |
| A14, A15, A17 | `:349-365` |
| R79 loads a list; any key may verify; `alg` restricts | `:148-150` |
| A16 added, A13 removed, R80 unchanged | `:360-362`, `:151-152` |
| The four new Negatives | `:388-390`, `:381-387`, `:394-399`, `:400-402` |
| User-visible: 401 with `TOKEN_KID_UNKNOWN` for every source | R23, R38, R39 (except the R33-refused case, which R38 covers) |
| User-visible: several keys under one `kid` all load | R79 |

The change documents no command. Every hunk is claimed by the commit message.

**The pull request.** On the diff `cd2f261..HEAD`, the title and description still describe the design that this commit removes.

**2a. The title is false in part (substantive).**
- "and add TOKEN_REALM_UNKNOWN" is not true of the diff, which adds no such code.
- **Request:** "docs(adr): define which responses ADR-0091 R39 counts as an answer".

**2b. Several sentences of the description are false on this diff (substantive).**

| Sentence | Request |
| --- | --- |
| "answers the first question with a reason code of its own" | Delete. The 404 gets `TOKEN_KID_UNKNOWN` (R23). |
| "**Result** (an answer, a missing realm, or a failure)" | "an answer, a 404, or a failure" |
| R39 bullet: "a missing realm when … ; a failure in every other case, such as a 404 for a provider or for a realm with keys loaded" | "a 404 when a request of the load got a 404; a failure in every other case" |
| R23 bullet: "a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)" | "a 404 `TOKEN_KID_UNKNOWN`" |
| R79 bullet, all of it, and "A13 rejects loading the rest of such a JWKS" | R79 loads the usable entries under one `kid` as a list. Any key of the list may verify a token, and an entry with an `alg` verifies only that `alg`. Name A16 in place of A13. |
| "ADR-0095 R16 lists the three codes under ADR-0091 R23" | "the two codes" |
| User-visible bullet 1 (`TOKEN_REALM_UNKNOWN`) | "…gets 401 and `TOKEN_KID_UNKNOWN`, for every source". This matches the commit's own user-visible line. |
| User-visible bullet 4: a JWKS "with different key material, a different `alg`, or an `alg` in only one of them fails the load" | Keep only the part about a response other than a 404 that is longer than 1 MiB. |
| "#208 (e759672a) gives `TOKEN_REALM_UNKNOWN` for a missing realm…" | Delete, or say that #208 implements the earlier design. I could not check either commit locally. |
| "A 404 for a realm in `keycloak.requiredRealms` counts like a 404 for any other realm with no keys loaded, as on `main`" | "…counts like a 404 for any other source". The keys-loaded condition is gone. |

**2c. Read the other way, these hunks are not claimed by the title or the description (substantive):**
- A16 and A17
- The Negatives at `:388-390`, `:394-399` (no warning for a 404 after a required source has keys), and `:400-402`
- The ADR-0095 Justification sentence on a 404 (`adr-0095:119-121`)

**Request:** a description sentence for each, which can be taken from the commit message.

## Item 3: boundaries, partitions, and the negative control

*Analogue: the claimed partitions are provider or realm, required or not, and keys loaded or not.*

- All of them now land on one row of R23. The Negatives cover the provider and proxy case (`:381`), the deleted realm (`:388`), and the required source (`:394`).
- The negative control is the failure row of R39 (timeout, 5xx, a 200 that is not a JWKS, an R80 refusal), which still gives 503.

**3a. R79 has no limit of its own on per-request cost (substantive).**
- R79 moves the bound on keys per `kid` from one key to "whatever their number". `:308` says R80's 1 MiB "bounds … the length of a list".
- A 1 MiB JWKS holds about 2,500 RSA-2048 entries under one `kid`.
- A token with that `kid` and a bad signature is never cached (R60), so each such request tries every key that matches its `alg` or has none (R79).
- That is roughly 100 ms of RSA verification for one header. The per-request budget is 5 ms.
- The list length is set by the source. Every realm of the Keycloak is trusted (R1), so a single tenant's realm sets it. The caller chooses how often to send such tokens.
- **Request:** a limit on usable keys per `kid` in R79, derived from the 5 ms budget, plus what the agent does past that limit. Alternatively, a Negative that states this cost and who controls it.

## Item 3a: level, placement, and the environment

`none`.
- The rules stay in the ADR they belong to, and the cross-ADR citations match each other.
- The repository's Markdown gate (`make lint`, which runs `markdownlint-cli2` through `npx`) needs the network, so I did not run it.
- I checked by hand that the changed lines stay within 120 columns. The only longer lines are the existing link lines.

## Item 4: names by content, not by position

`none`. Every cross-reference uses an R or A identifier. Removing A13 leaves a gap next to the unused A12, and nothing cites A13.

## Item 5: the failure report

`none`. An ADR has no checklist of its own. Each rule's detection is the reason code it names, and R23 maps every result to a code.

## Item 6: what the writer says it verified

Neither the commit message nor the description gives an exemplar or a bad case for the rewritten rules: for example, a walk of R38 and R39 over a 404 after an on-demand load, or of R79 over a two-entry JWKS. They do not state that one was made.

## Item 7: siblings of the change

- I searched for `TOKEN_REALM_UNKNOWN`, "missing realm", `ADR-0091 A13`, and `R79` across the repository at `HEAD`, Go code included, and found no stale site.
- I checked ADR-0092 R2, ADR-0093 R3, and ADR-0095 A2 and R16 against the new R23, and they agree.
- **Taste:** the Negative at `:400-402` repeats the last sentences of `:405-407`, which say that a key added under a held `kid` is checked against the held keys without a load. One of the two could go.
- The description says the code of these rules lives in #208, which implements the earlier design. That is filed under 2b.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The result "a 404" shares its name with the HTTP status, so some sentences read as tautologies | Substantive | `adr-0091:69, 144, 186, 289, 350, 354, 382, 389, 394`; `adr-0095:131` | 1 |
| "Every JWKS that a source publishes loads" ignores R80 | Substantive | `adr-0091:305` | 1 |
| The PR title still adds `TOKEN_REALM_UNKNOWN` | Substantive | PR title | 2 |
| The PR description describes the removed missing-realm result, the refusal in R79, A13, and three codes | Substantive | PR description | 2 |
| A16, A17, three Negatives, and the ADR-0095 sentence on a 404 are not claimed in the description | Substantive | PR description | 2 |
| R79 lets one `kid` cost about 2,500 verifications per request; only the 1 MiB limit bounds it | Substantive | `adr-0091:148-150, 308` | 3 |
| The Negative at `:400-402` repeats part of the one at `:405-407` | Taste | `adr-0091:400` | 7 |

I could not run the drift script on Markdown or the Markdown gate without the network. I could not resolve commits `e759672a` and `d1607e02` locally.
