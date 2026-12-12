# Final review: `08d388e..HEAD` (b6b79c5, "docs(adr): drop TOKEN_REALM_UNKNOWN and keep every key under one kid")

The change has five substantive findings and one taste finding. The biggest problem is the pull request text: its title, description and "User-visible changes" still describe the design this commit removes.

**Inputs.** No task statement was handed over. Item 2 takes the claimed cases from the commit message alone, and from the pull request title and description, which I read over `cd2f261..HEAD`. There was no previous report. The change touches only the ADR Markdown files, so every item uses the "change with no code" analogues (§2a).

- **Drift script:** I ran `comment-drift.py 08d388e HEAD` and `--history cd2f261 HEAD`. Both printed nothing, because the script does not parse Markdown.
- **Skills loaded:** `change-description-authoring` and `english-developer-style`. `docs-page-authoring` is not installed, so the items file only what their own text states. `test-authoring` and `root-cause-fix` do not apply: there are no tests and no code fix.

## Item 1: comments consistent with the code and with each other
*Analogue: every statement the change adds or edits, checked against the rules it cites.*

**F4 (substantive). R79 does not say which code an `alg` mismatch gets, and two Negatives give two codes.**
- **Where:** ADR-0091 R79 (`:148–150`) says "a key from an entry with an `alg` verifies only a token with that `alg`". The new Negative (`:399–401`) and the edited R80 Negative (`:405–407`) say such a token gets "`TOKEN_SIGNATURE_INVALID` or `TOKEN_ALG_NOT_ALLOWED`".
- **Why it is a problem:** R41 gives `TOKEN_ALG_NOT_ALLOWED` only to an `alg` outside its list. ADR-0095 R16 (`:97`) cites only R41 for that code.
  - Take a PS256 token whose `kid` lists only an RS256 entry. No rule produces `TOKEN_ALG_NOT_ALLOWED` for it.
  - An implementer reading the Negatives may still emit it, and the R16 table would then miss R79.
- **Request:** R79 names the code a token gets when no key under its `kid` allows its `alg`. The two Negatives then name that one code. If the code is `TOKEN_ALG_NOT_ALLOWED`, ADR-0095 R16 also cites R79.

**F5 (substantive). "A 404" names both an HTTP status and a result, and some sentences have to be read twice.**
- **Where:**
  - Terms `:69` ("an answer, a 404, or a failure")
  - R39 `:186` ("a 404, when a request of the load got a 404")
  - A14 `:350` ("a 404 for any source is a 404 rather than a failure")
  - A15 `:354` ("Count only a 404 of the discovery document of R4 as a 404")
  - A17 `:363` ("whose source answered a load with a 404"). "Answered" now collides with the result "an answer".
  - Justification `:289` ("R23 gives a 404 the code of an answer")
  - Negatives `:383` and `:389` ("whose result under R38 is that 404" / "is a 404")
- **Why it is a problem:** A14 and A15 read as tautologies. A17 reads as if a 404 were an answer, which is the reading that `main`'s R39 had and that this change replaces.
- **Request:** give the result a name of its own, defined once in Terms (for example "not found", "a load that ends with a 404"). Use it at every place listed above, and keep "404" for the HTTP status. In A17, write "whose last load ended with a 404" instead of "answered".

**T1 (taste). One cost is stated twice.** The new Negative at `:399–401` repeats the last two sentences of the R80 Negative at `:405–407`: a key added under a `kid` the agent already holds is checked without a load. Cutting the copy in the R80 bullet removes one of the two places F4 has to fix.

I checked the rest against the rules they cite and found nothing else: R28 and R36 against a 404 that keeps keys, R38 and R31 against "up to a minute after it ends", and A14 against R14 and R17. From memory, the citations of RFC 7517 §4.4 and §4.5 match the RFC: §4.5 gives keys of different `kty` as the example of a shared `kid`. I could not fetch the RFC (no network). No coined terms.

## Item 2: claimed cases covered
*Analogue: the claimed cases and the sections that handle them.*

**Commit message.** Every claim has its section:

| Claim | Section |
| --- | --- |
| A load ends in an answer, a 404, or a failure | R39 `:183–190`, Terms `:69` |
| A 404 for any source keeps the keys | R28 `:159–160` |
| A 404 gives `TOKEN_KID_UNKNOWN` | R23 table `:144` |
| `TOKEN_REALM_UNKNOWN` is dropped | R23, ADR-0095 R16 |
| ADR-0095 does not count a 404 as an outage | ADR-0095 `:119–121` |
| A14, A15, A16, A17 | `:349–365` |
| A13 is removed | ✓ |
| R79 loads a list, with the `alg` filter | `:148–150` |
| R80 stays | `:151` |
| The four new costs | `:388–390`, `:381–387`, `:394–398`, `:399–401` |

The commit names no command to run, and every hunk falls under a claim. The R80 Negative's change from "held key" to "held keys" follows from R79.

**F1 (substantive). The pull request title and description make claims that the diff `cd2f261..HEAD` contradicts.** Each row's request is the false part deleted or corrected as shown.

| Text | Claim | What the diff does |
| --- | --- | --- |
| Title | "and add TOKEN_REALM_UNKNOWN" | No such code; e.g. "…and give a 404 the code of an answer" |
| ¶1 | "answers the first question with a reason code of its own" | Decided on 2026-11-25: a 404 gets `TOKEN_KID_UNKNOWN` (A17) |
| ¶2 | Problem: a deleted tenant is reported as a token with an invented `kid` | The diff keeps that and records it as a cost (`:388–390`). Restate it as an accepted cost, not as the problem fixed |
| ¶3 | "**Result** (an answer, a missing realm, or a failure)" | "an answer, a 404, or a failure" |
| R39 bullet | "a missing realm when … the source is a realm, and the realm has no keys loaded; a failure … such as a 404 for a provider or for a realm with keys loaded" | Any 404 to any request of the load gives a 404, for every source |
| R23 bullet | "a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)" | A 404 gives `TOKEN_KID_UNKNOWN` |
| R79 bullet | Loads one key only when material and `alg` match, refuses any other pair; "A13 rejects…" | Loads every usable entry as a list, with the `alg` filter; A13 is gone, A16 rejects refusing |
| ¶ after list | "A14 rejects counting that 404 as a failure" (a required realm) | A14 now covers any required source |
| ¶ after list | "ADR-0095 R16 lists the three codes under ADR-0091 R23" | Two codes |
| User-visible 1 | 401 with `TOKEN_REALM_UNKNOWN` instead of `TOKEN_KID_UNKNOWN` | Delete |
| User-visible 4 | Two usable entries under one `kid` with different material or `alg` fail the load | They load (the 1 MiB part still holds) |
| Negatives ¶ | "the tokens of a realm with no keys" get 401 | Any source whose result is a 404 |
| Scope ¶ | "#208 (e759672a) gives `TOKEN_REALM_UNKNOWN` for a missing realm" | That is now a code the record drops. Say #208 must drop it and the R79 refusal (see item 7) |
| Scope ¶ | "Alternative A12 is not used" | A12 and A13 are not used |
| Scope ¶ | "ADR-0104 in #329 cites these rules as this change leaves them (d1607e02)" | Unverifiable here (no such object, no network). This commit changed R23, R39 and R79 after any earlier citation, so check #329 against b6b79c5 |

What declining costs: the squash or reviewer reads a design the record rejects. The title becomes a commit subject announcing a reason code that does not exist.

**F2 (substantive). The description does not claim several outcomes of the diff.** Each should be a line under "User-visible changes" or a sentence in the What slot (`change-description-authoring` §2, *The slots*):

1. A 404 for a provider, or for a realm with keys loaded, now gives 401 `TOKEN_KID_UNKNOWN` instead of 503 `TOKEN_KEYS_UNAVAILABLE`. On `main`, R39 makes it a failed load and R38 gives the 503. This is a break for clients that react to the 503, and it belongs first.
2. Several usable keys under one `kid` now load as a list, and a token passes when any key verifies it.
3. An entry with an `alg` verifies only a token of that `alg` (R79). This is new relative to `main`.
4. The Negatives this commit adds are not named:
   - a token of a deleted realm gets the same code as a token with an invented `kid`;
   - a 404 that starts after a required source has keys logs no warning;
   - a key added under a `kid` the agent already holds waits for an answer.
5. ADR-0095's new Justification sentence, and A16 and A17.

## Item 3: boundaries, partitions, and the negative control
*Analogue: the partitions the change claims, and the limits it sets.*

The partitions are covered:
- **Kinds of source:** provider, marked provider, required realm, other realm, with and without keys. "Any source" in R39 and A14 covers them.
- **Where the 404 comes from:** discovery or `jwks_uri` (A15), and the proxy versus Keycloak (`:291–296`).
- **Bodies:** a refused body versus a 404 body (R80 skips the 404).
- **Negative control:** "The agent does not read the body of a 404". It is present.

**F3 (substantive). The only bound on R79's list of keys is R80's 1 MiB, which is far too loose for the 5 ms request budget.**
- **Where:** R79 (`:148–150`, "whatever their number"). The Justification at `:308–309` says the 1 MiB limit bounds "the length of a list (R80)".
- **The size it allows:**
  - **Entries per `kid`:** a 1 MiB JWKS holds roughly 2,500 RSA-2048 entries (about 420 bytes each) or about 7,000 P-256 entries (about 150 bytes each) under one `kid`.
  - **Per-token cost:** a token that names that `kid` with a bad signature is tried against every entry that admits its `alg`. At tens of microseconds per verification, that is tens to hundreds of milliseconds per token.
  - **Repeat cost:** a refused token is not cached (R60, `:248`), so every request with it pays again, at the caller's choice.
- **The rule it breaks:** AGENTS.md says a count that a PIP controls needs a bound at any size, and that a request has 5 ms. The JWKS is untrusted bytes from the source.
- **Before this commit:** one key per `kid`, so the per-token cost did not depend on the JWKS.
- **Request:** derive a limit on the usable entries under one `kid` from the 5 ms budget, and state in R79 what exceeding it does (refuse the response under R39, or load a fixed number). Then correct `:308–309` to name that limit.

No pre-existing state applies: this is a Proposed record.

## Item 3a: level, placement, and the environment
None. The rules sit under the right headings of ADR-0091 (R79 and R80 under "Finding a key"; R39 and R81 under "Reloads"), and their layer tags match `docs/decisions/README.md`. The repository's Markdown gate (`npx markdownlint-cli2`) needs the network and was not run. Instead I checked by hand: no added line exceeds the configured `MD013` limit of 400.

## Item 4: names by content, not by position
None. I checked the added headings, the cross-references (all by rule number), and the "of the two" at `:294`, which names Keycloak and the proxy in the same paragraph.

## Item 5: the failure report
None. The record has no checklist, and every changed rule names the code or the action a reader can observe. F4 covers the one rule that does not.

## Item 6: what the writer says it verified
The commit and the description state no check: no example JWKS or 404 run against the new R39 and R79, and no review of #208 against them. That is noted here, not filed.

## Item 7: siblings of the change
- **In this repository:** I grepped for `REALM_UNKNOWN`, "missing realm", `A13`, `TOKEN_KID_UNKNOWN`, `TOKEN_KEYS_UNAVAILABLE`, and R38, R39 and R79 across the docs and Go outside `policies/`. The hits are ADR-0092 R2, ADR-0093 R3, and ADR-0095 R16, its Justification and A2. All are consistent; only A17 still says "missing realm", deliberately. `internal/token` has no `TOKEN_REALM_UNKNOWN`.
- **Outside it:** #208 implements `TOKEN_REALM_UNKNOWN` and the R79 refusal, per the description, and ADR-0104 in #329 cites these rules. I could not read either head (no network, no local refs). Both are siblings that this change makes stale. The request is to name them in the Scope paragraph, which F1 covers.

## Item 8: cases added at one site
None. This is a docs page, which has no members under §2a. For information: R39 was rewritten in ee87eb1, 9aaebed, f75b1df, f1afeaf and b6b79c5 on this branch.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F1: Title and description claim `TOKEN_REALM_UNKNOWN`, "missing realm", the R79 refusal, A13, three codes and #208's code, which the diff contradicts | Substantive | PR title, description | 2 |
| F2: Description omits 404 → 401 for providers and realms with keys (was 503), R79's list and `alg` filter, and the new Negatives, A16 and A17 | Substantive | PR description; ADR-0091 R23, R39, R79 | 2 |
| F3: R79's list per `kid` is bounded only by 1 MiB; thousands of verifications per uncached refused token break the 5 ms budget | Substantive | ADR-0091 `:148–150`, `:308–309` | 3 |
| F4: R79 does not give the code for an `alg` mismatch; the Negatives say "SIGNATURE_INVALID or ALG_NOT_ALLOWED", and ADR-0095 R16 cites only R41 | Substantive | ADR-0091 `:148–150`, `:399–401`, `:405–407` | 1 |
| F5: "a 404" names both the HTTP status and a result; A14, A15 and A17 read as tautologies | Substantive | ADR-0091 `:69`, `:186`, `:289`, `:350`, `:354`, `:363`, `:383`, `:389` | 1 |
| T1: The added-key-under-held-`kid` cost is stated in two Negatives | Taste | ADR-0091 `:399–401`, `:405–407` | 1 |

Checks I could not do: read #208, #329, e759672a or d1607e02 (no network, no local objects); fetch RFC 7517; run markdownlint; and get any output from the drift script, which does not parse Markdown.
