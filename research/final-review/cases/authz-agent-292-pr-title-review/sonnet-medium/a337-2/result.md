# Final review: `08d388e..HEAD` (b6b79c5, one commit), against merge base `cd2f261`

**Sources used.** There is no task statement, so the claimed cases come from the commit message, as you said. I also read the pull request title and description, which were handed over, against the diff from `cd2f261`. The change touches only docs (four ADR files), so I used the analogues of §2a. I did not run `comment-drift.py`, because there is nothing for it to parse. I did not load the owner skills (`english-developer-style`, `change-description-authoring`, `apm-authoring`), so every finding below is filed on its own text. There is no previous report. No file was changed.

The commit reverses the design the pull request text describes. Commit b6b79c5 drops `TOKEN_REALM_UNKNOWN` and the "missing realm" result, and it loads several keys under one `kid` where the description says R79 refuses them. The diff from `cd2f261` therefore contradicts most of the title and the description.

## Item 1: Comments consistent with the code and with each other (analogue: every statement the change adds or edits)

**Finding 1 (substantive): R79 and the Negatives leave the code of an `alg` mismatch open.**
- R79 (`...adr-0091...md:147-150`) says a key from an entry with an `alg` "verifies only a token with that `alg`".
- R41 gives `TOKEN_ALG_NOT_ALLOWED` only for algorithms that are not allowed at all (HMAC, `none`, others). R43 gives `TOKEN_SIGNATURE_INVALID` for a signature that does not verify.
- A PS256 token under a `kid` whose only key is listed for RS256 is an allowed `alg` with no key that may verify it. No rule says which code it gets.
- The Negatives (lines ~399-405) say "`TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID` (R41, R43)". That hedge is the gap, and R41 does not support the first code for this input.
- If declined, two implementations can answer one token with different 401 codes, and the audit and metric codes split on it.
- Request: a sentence in R79 or R43 naming the code of a token whose `alg` no key under its `kid` accepts. Then drop the "or" from the Negatives.

**Finding 2 (taste): the RFC claim in A16 and the Justification is wider than the RFC.**
- A16 and the Justification say RFC 7517 §4.5 "allows" keys of different `kty` under one `kid`.
- §4.5 says `kid` values within a set SHOULD be distinct and gives different `kty` as one example where sharing may be acceptable.
- R79 also loads same-`kty` entries, which the RFC does not endorse. A16's first reason (the agent would load none of the keys the source adds) already carries the rejection.
- Alternative: "allows, as an example" or drop the RFC clause. The claim then stays true.

**Not findings:**
- Added sentences: I found no `now`, `no longer` or `used to`, and no sentence that needs parsing twice.
- Terms: the change coins none. "Result" and "Last result" are defined once in the Terms list before any use, and the old "result" of verification is renamed "verification result" at R74 and R56. The remaining "result" in line 28 and line 224 (the M2M test) is ordinary sense.
- Text outside the diff that states the old rules:
  - ADR-0092 R2, ADR-0093 R3, and ADR-0095 R16, the intro and A2 now cite R23.
  - ADR-0095's Justification now says a 404 is not an outage.
  - `docs/decisions/README.md:44` says "Defers: ADR-0091 R38 to #208". That is an example of a PR footer, not a statement about the keys code, so it is not a sibling.

## Item 2: Claimed cases covered (analogue: the section or rule that handles each case)

| Claimed case | Rule that handles it |
| --- | --- |
| A 404 for any source, realm or provider, with or without keys, keeps the keys and gives `TOKEN_KID_UNKNOWN` | R39 item 2, R23 table, R28, Justification |
| A load ends in an answer, a 404, or a failure | Terms, R39 |
| R23 maps each result to a code | R23 table |
| ADR-0095 R16 drops `TOKEN_REALM_UNKNOWN` | ADR-0095 R16 table: this diff has no hunk that removes it, because the code was never on `cd2f261` |
| Justification of ADR-0095 says a 404 is no outage | ADR-0095 Justification |
| A14, A15 and A17 reject their alternatives; A16 replaces A13 | Alternatives section |
| R79 loads a list, and a token passes when any key verifies | R79 |
| R80 | R80, Justification |
| Four new Negatives | Consequences |

I checked every claimed case against a rule. No claim lacks one except the code of an `alg` mismatch (Finding 1).

**The pull request.** The merge base `cd2f261` is in the repository and I computed the diff from it. Each field was read on its own.

**Finding 3 (substantive): the title and most of the description claim changes this diff does not make.** Nothing is wrong with the hunks themselves. The two fields describe the design that b6b79c5 reverted. Quoted parts of the title and description against the diff:
- Title: "…and add TOKEN_REALM_UNKNOWN". No hunk adds the code. R23 and ADR-0095 R16 give no `TOKEN_REALM_UNKNOWN`, and A17 rejects it. The sentence "R23 maps … a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)" is false for the same reason.
- "The redesign of the trusted providers … answers the first question with a reason code of its own" is false. The diff answers it with no code of its own.
- "**Result** (an answer, a missing realm, or a failure)" is false. The Terms entry says "an answer, a 404, or a failure".
- "R39 decides … a missing realm when … the source is a realm, and the realm has no keys loaded" is false. R39 item 2 reads "a 404, when a request of the load got a 404", for any source.
- "A 404 for a provider or for a realm with keys loaded" is a failure. This is false, because R39 now counts it as a 404 and keeps the keys.
- "A 404 for a realm in `keycloak.requiredRealms` counts like a 404 for any other realm with no keys loaded" is false as written. A required source now counts like every other source.
- "R79 loads … only when they share key material and `alg`, and refuses the response for any other pair … A13 rejects loading the rest of such a JWKS" is false. R79 loads every usable entry as a list, and the alternative is A16. There is no A13 in the file.
- "ADR-0095 R16 lists the three codes under ADR-0091 R23" is false. R16 lists `TOKEN_KID_UNKNOWN` (R23, R39) and `TOKEN_KEYS_UNAVAILABLE` (R23, R37, R38) and no third.
- "A token whose realm got a 404 … is refused with 401 and `TOKEN_REALM_UNKNOWN` instead of `TOKEN_KID_UNKNOWN`" is false. The code stays `TOKEN_KID_UNKNOWN`, and the diff from `cd2f261` changes no outcome there.
- "A JWKS that lists two usable entries under one `kid` … fails the load" is false. It loads all of them.
- "Negative consequences … a 404 from a proxy with no route gives the tokens of a realm with no keys 401 rather than 503; where nothing routes traffic by `/ready`, so do the tokens of a required realm that never loaded a key" is partly true, but it is no longer limited to a realm with no keys. The deleted-tenant Negative is true.
- "Alternative A12 is not used" is true, but the file has a gap A11 to A14 that the diff does not explain (see Item 4, Finding 5).
- "The keys code … is in the stack that ends in #208 (e759672a) gives `TOKEN_REALM_UNKNOWN`" is not supported by this diff and now claims code that returns the wrong code.
- I did not check the sentence about #329 or the architect date 2026-11-23. The commit message gives 2026-11-25 for the later decision, which makes the date in the description stale.

Parts that do hold are R38's exceptions, R80 (1 MiB, 1048576 bytes, after gzip), R81 (the warning for a source that is not required), and the R23, R38, R39 split of one code over three rules.

If declined, the pull request merges with a description that tells reviewers and implementers a code exists that the ADRs reject.

Request: rewrite the title and description from this diff. The commit message is a fair starting point.
- Suggested title: `docs(adr): define which responses ADR-0091 R39 counts as an answer and a 404, and load all keys under one kid`.
- Drop the second paragraph and the stack-#208 paragraph. Correct "User-visible changes" and "Negative consequences" to the commit message's.
- Correct the alternatives list to A14, A15, A16 and A17.

**Hunk-to-claim reading:** every hunk is claimed by the commit message. The R74 and R56 rename of "result" to "verification result" and the rewording of R28 belong to the new Term. They are claimed only implicitly, so the corrected description should name them.

**Commands the change tells someone to run:** none.

## Item 3: Boundaries, partitions, and the negative control (analogue: the genres, modes and situations the change claims, and the statement of what does not apply)

This is a docs change with no trial, so nothing is owed on the control arm of a test. The partitions are the sources and results:
- Sources: a realm and a provider. Both are named by the R39 text and the Justification.
- Realm with keys loaded, and realm without. Both are named.
- Required and not required. Both are named, in R81 and in the Negatives.
- Results: an answer, a 404, a failure, and no result. All are in the R23 table.
- Boundary of R80: 1 MiB is "longer than 1 MiB (1048576 bytes)", so a body of exactly that size passes. The 404 exempt case is named. No partition is missing here.

A list of keys under one `kid` has the empty-after-filtering case: a JWKS whose entries under a `kid` are all unusable. R24, R42 and the "key the agent cannot use counts as absent" in R28 cover it.

The state-the-agent-meets question needs no answer, because this change reads no earlier format.

Added instructions: none for a skill or instruction file, so no table.

## Item 3a: Level, placement, and the environment (analogue: file placement and the registration entries)

none. The edits sit in the ADR files that already own the rules, and the new Terms follow the list's layout. The index in `docs/decisions/README.md` needs no new entry, because no file is added.

## Item 4: Names by content, not by position (analogue: headings, cross-references, case names)

**Finding 5 (taste): the alternatives skip A12 and A13.** The list runs A8 to A11, then A14 to A17. A reader who looks for A12 or A13, which the pull request text mentions, finds nothing. The alternative: renumber the new ones A12 to A15, so the cross-references to A14 to A17 change in the same commit. The author has chosen to keep the numbers, so I expect this to be declined.

The R23 table, R39 list and A-numbers otherwise name things by content.

## Item 5: The failure report (analogue: detection)

none. No rule here has a detection of its own beyond what a reader can check. R39's cases are each a distinct observable (JWKS document, 404, anything else).

## Item 6: What the writer says it verified (analogue: exemplar and bad case)

The commit message states no check, and none can run on this change. The pull request text states none either. So the report says that no evidence is stated. The caller's stated gate is `make mutation-diff` for Go changes, and this change has no Go code.

## Item 7: Siblings of the change

- Members added to sets: Terms (Result, Last result), R79, R80, R81 and A14 to A17. I searched for the set sizes ("both", "two", "three codes"), and no sentence still counts the codes as before.
- Texts that state the old behavior as current: I searched `R38`, `R39` and `TOKEN_KID_UNKNOWN` across `docs/`. The hits are in ADR-0091, ADR-0092 R2, ADR-0093 R3, and ADR-0095 (intro, R16 table, Justification, A2). The change updates every one of them.
- The README footer example "Defers: ADR-0091 R38 to #208" is a template, so it needs no edit.
- No sibling with a stale statement was found.

## Item 8: Cases added at one site (analogue: rules of an instruction file)

No member of a skill or instruction file is in this change, and a docs page has no members, so the answer is `none`.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Title and description describe the reverted design: `TOKEN_REALM_UNKNOWN`, "missing realm", R79 refusing, A13, a three-code R16 | Substantive | PR title and description, "…and add TOKEN_REALM_UNKNOWN", "R39 decides which result a load ends with…" | 2 |
| Code of a token whose `alg` no key under its `kid` accepts is unspecified; the Negatives hedge between two codes | Substantive | `...adr-0091...md:147-150`, Consequences (R41, R43) | 1 |
| The RFC 7517 §4.5 claim is wider than the RFC | Taste | A16, Justification | 1 |
| The Alternatives skip A12 and A13 | Taste | `...adr-0091...md:349-365` | 4 |

I did not check the references to #329, #208 and #289, or the architect's decision dates, because there is no network.
