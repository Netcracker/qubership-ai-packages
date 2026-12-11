# Final review: `08d388e..HEAD` (b6b79c5), read against the pull request from merge base `cd2f261`

**Inputs.** There was no task statement, so the claimed cases come from the commit message of b6b79c5 and the pull request text. The change is documentation only (four ADR pages), so I used the §2a analogues. I did not run `comment-drift.py` because there is no code to parse. I read the diff `cd2f261..HEAD` in full: ADR-0091, ADR-0092 R2, ADR-0093 R3 and ADR-0095. I did not load the owner skills (`change-description-authoring`, `english-developer-style`, `apm-authoring`). Findings cite the form's own rules, and the wording findings rest on the form's text alone.

## Item 1: comments consistent with the code and with each other (analogue: statements the change adds or makes false)

**F1 (substantive): the title and most of the description say the opposite of the diff.** The pull request merges the whole branch from `cd2f261`. Its last commit, b6b79c5, removes `TOKEN_REALM_UNKNOWN` and the missing-realm result. Neither appears anywhere in the diff from the merge base. These sentences are false:
- Title: "…and add TOKEN_REALM_UNKNOWN". The first half fits only in part, because a 404 is no longer an answer but a result of its own.
- "answers the first question with a reason code of its own".
- "**Result** (an answer, a missing realm, or a failure)". The glossary says "an answer, a 404, or a failure".
- The R39 bullet: "a missing realm when … the source is a realm, and the realm has no keys loaded; a failure … such as a 404 for a provider or for a realm with keys loaded". R39 item 2 is "a 404, when a request of the load got a 404", for any source.
- The R23 bullet: "a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)". The table maps a 404 to `TOKEN_KID_UNKNOWN`.
- The R79 bullet: "as one key only when they share key material and `alg`, and refuses the response for any other pair … A13 rejects loading the rest of such a JWKS". R79 now loads every usable entry as a list, and A13 is gone. A16 (which the description never mentions) rejects the refusal.
- "ADR-0095 R16 lists the three codes under ADR-0091 R23". The diff adds R23 to the `TOKEN_KEYS_UNAVAILABLE` row only.
- "#208 (e759672a) gives `TOKEN_REALM_UNKNOWN`…". The ADR no longer has that code.
- User-visible change 1: "refused with 401 and `TOKEN_REALM_UNKNOWN` instead of `TOKEN_KID_UNKNOWN`".
- User-visible change 4: "two usable entries under one `kid` with different key material, a different `alg`, or an `alg` in only one of them fails the load". Now only a response over 1 MiB fails. Such a JWKS loads all of its keys.
- Negative consequence 1: "a 404 from a proxy with no route gives the tokens of a realm with no keys 401 rather than 503". Under the diff this holds for tokens of any source whose last result is a 404, not only a realm with no keys. The deleted-realm negative is the one the description says it is.

Request: rewrite the title and the description from the b6b79c5 commit message. If they go out as they are, the architect's decision of 2026-11-25 contradicts the text a reviewer reads, and a reviewer approves a code that does not exist.

**F2 (substantive): the refusal code for a list of keys under one `kid` is undefined.** The place is ADR-0091 R79 with R41 and R43, and the Negatives that cite "`TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID`". R79 says a key with an `alg` "verifies only a token with that `alg`". It does not say which code a token gets when no key of the list verifies it and the reasons differ. Example: entry A has `alg` RS256 and entry B has no `alg` and a mismatching signature. A PS256 token fails A on `alg` and B on signature. R77 leaves the order of checks to the implementer only across checks, so two implementations can return different codes. Request: one sentence in R79 or R43 that picks the code, for example the code of the key without a mismatching `alg`.

**F3 (taste): R28 and R36 still say "a reload that fails keeps the keys".** R39 now gives a 404 its own result, distinct from a failure. R28's second sentence still covers a 404, so the text stays true. Naming "a reload that ends in a failure or a 404" would match the new terms.

**F4 (taste): "result" now has two meanings.** The change renames R74 and R56 to "verification result", but R54 and R55, R62 ("The cache holds the result of the verification") and lines 28 and 224 (the M2M test result) use the bare word. Reading `result` in R62 as the glossary's **Result** is possible. "store" in "a load stores a result" also sits beside the policy "store" of R67. Request: say "verification result" in those places.

Coined terms: **Result** and **Last result** are defined once, in the glossary, before use. I list no coinage. Over-compressed sentences: none that I had to parse twice. The Justification sentence "A result stored during the wait decides as any last result does, because a 503 after an answer would report an outage that did not happen" is dense but readable.

No comment narrates the change. R23 to R38, the ADR-0092 R2, ADR-0093 R3 and ADR-0095 R16/A2 citations are consistent with each other.

## Item 2: claimed cases covered (analogue: the section that handles each case)

Claimed cases from the commit message and the pull request text:
- Answer, 404 and failure each map to a code. R23 table and R39 cover them.
- A canceled or timed-out wait. R38 covers it.
- A load that R33 refused has no result. R38 covers it.
- A list of keys under one `kid`, with a token passing when any key verifies. R79 covers it.
- A response over 1 MiB. R80 covers it.
- The warning of a source that is not required. R81 covers it.
- A14 and A15 are present, with A17 for a code of its own. A13 is removed. ADR-0092 R8 is untouched.

There is no executable detection, because it is an ADR. R79's "any key of the list verifies" has no stated outcome for mixed failures (F2). No command is told to run.

**F5 (substantive): hunks the description does not claim.** The description is handed over, so each unclaimed hunk is read as a finding:
- the ADR-0095 Justification change ("404 does not count as such an outage");
- the R28 sentence rewrite;
- the "verification result" renames of R74 and R56;
- A16 and A17;
- the Negatives on two requests with the same token getting different codes, and on a key added under a held `kid`;
- the R79 and R80 retention behaviour.

Request: claim each in the rewritten description (F1), or move it to its own change. If declined, a reviewer misses semantic changes that sit outside the described scope.

Claims I could not verify, because the branch has no `#208`, `#329` or ADR-0104: "the stack that ends in #208", "ADR-0104 in #329 cites these rules", and "Closes #289".

## Item 3: boundaries, partitions, negative control (analogue: genres and the statement of what does not apply)

none. The 1 MiB boundary is stated exactly ("longer than 1 MiB (1048576 bytes)"), and R80 exempts a 404. Negatives state what does not apply: the key withheld by R80, the 404 of a proxy, and a required source. This is not a skill or an instruction file, so there is no table of added instructions.

## Item 3a: level, placement, environment

none. The rules sit in the ADR that owns them, and the three citing ADRs point to R23. I did not run a gate.

## Item 4: names by content

none. References use rule numbers and content ("the wait of R71").

## Item 5: the failure report

none. There are no assertions. A detection for each rule is not stated (see Item 2).

## Item 6: what the writer says it verified

No evidence is stated. The commit message and the description carry no run of a checker, and neither names a mutation or a red run. For a docs-only change, the analogue would be a stated exemplar that passes and a bad case that fails; none is named.

## Item 7: siblings

I searched for citing texts of R23, R38 and R39 (`git grep` over `docs` outside ADR-0091). ADR-0092 R2, ADR-0093 R3 and ADR-0095 R16 and A2 are updated. `docs/decisions/README.md:44` ("Defers: ADR-0091 R38 to #208") still names R38, whose meaning changed, but it states a deferral and is not a description of behaviour. No other text states the old behaviour as current. The old R39 count rule ("a 404 counts as an answer only for a realm with no keys loaded") is gone from every file.

## Item 8: cases added at one site

Members: R38, R39 and R23 each changed in three or more commits of the range (79e2135, f75b1df, f1afeaf, 48c2b03, b6b79c5).

- **R38, property "which result a token counts".** The cases are the wait (R71), the cancelation, the deadline, and the R33 refusal. Inputs I tried:
  - A token that arrives while the hourly reload runs. It neither starts nor joins an on-demand load, so it counts the last result. This is the same answer as a listed case that differs only in what the property does not depend on.
  - A token for a realm that gave up its place under R35. It has no result, gets 503, and the next load decides.

  Both get consistent answers, read from the text, so the entry is `none`.
- **R39:** the cases are the result classes of one decision tree, not a list of inputs, so `none`.
- **R23:** a table, the property's own content, so `none`.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Title and most of the description describe `TOKEN_REALM_UNKNOWN`, a missing-realm result, an R79 refusal and A13, which the diff does not contain | Substantive | PR title and description: "and add TOKEN_REALM_UNKNOWN", "a missing realm, or a failure", "A13 rejects loading the rest of such a JWKS", "ADR-0095 R16 lists the three codes", user-visible changes 1 and 4 | 1, 2 |
| R79 gives no code when no key of a list verifies and the reasons differ | Substantive | ADR-0091 R79, R41, R43 | 1 |
| Unclaimed hunks: ADR-0095 Justification, R28, R74/R56 renames, A16, A17, two extra Negatives | Substantive | the PR description (F5) | 2 |
| R28 and R36 say "fails" where a 404 now has its own result | Taste | ADR-0091 R28, R36 | 1 |
| "result" now means a load result and a verification result without a qualifier in R54, R55, R62 | Taste | ADR-0091 R54, R55, R62, lines 28 and 224 | 1 |

I could not check the claims about #208, #329/ADR-0104 and #289, because there is no network and the branch does not contain them.
