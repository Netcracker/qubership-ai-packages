# Final review of `08d388e..HEAD` (commit `b6b79c5`)

**Inputs.**
- There is no separate task statement. The claimed cases come from the commit message, and I read the PR description as a set of claims.
- The merge base `cd2f261` exists. The diff the PR will show is `cd2f261..HEAD`: four ADR files, ADR-0091, 0092, 0093, and 0095.
- There is no previous report.
- The change is docs only, so I used the §2a analogues and loaded `english-developer-style`. I did not load `apm-authoring`, because there is no skill or instruction file in the change. There is no `docs-page-authoring` among the four skills.
- The drift script has no code members to parse. I ran it over `cd2f261..HEAD` and it printed nothing.

**The PR title and description describe a different change from the one in the diff.** The commit under review (`b6b79c5`) removes `TOKEN_REALM_UNKNOWN`, the missing-realm result, and the refusal of one `kid` with two entries. The title and description still say the opposite. Finding 1 covers this.

## Item 1: Comments consistent with the code and with each other (analogue: statements one file makes about another, counts, citations)

Substantive findings: 1, 2, and 3.

Checked and consistent:
- ADR-0092 R2, ADR-0093 R3, and ADR-0095 R2, R16, and A2 cite R23 where they mean the code. Each matches R23's table of three codes.
- R28 matches R39: a 404 is not an answer, so it removes no key.
- R35, R31, R37, and R20 agree with the table. A realm that gave up its place has no result and gets 503; within the minute it gets 401.
- R74 and R56 were disambiguated to "verification result", which keeps them apart from the new term **Result**. Lines 28, 224, and 252 already say "of the M2M test" or "of the verification", so they do not collide with it.
- The RFC 7517 citations check out. Section 4.5 allows one `kid` for keys of different `kty`, and section 4.4 defines `alg`.
- Terms: **Result** and **Last result** are defined once in Terms, before use. "Stores" is covered by that definition. None is a coinage.

No sentence narrates the change ("now", "no longer").

- **Finding 1 (substantive).** The PR title and description state what this diff does not do. Item 2 lists each sentence, with the corrected claim.
- **Finding 2 (substantive).** The code a token gets when no key under its `kid` is eligible is not stated.
  - R79 (line 150) says an entry with an `alg` "verifies only a token with that `alg`". The Justification (line 307) says the same.
  - The Consequence at line 405 says such a token gets `TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID`.
  - R41 gives `TOKEN_ALG_NOT_ALLOWED` for an `alg` the agent does not accept at all. R43 gives `TOKEN_SIGNATURE_INVALID` for a signature that does not verify. Neither says which applies to an `alg` mismatch with the entry, or to a `kid` with two entries of different `alg` where none matches.
  - R77 resolves several failing checks, not one condition that fits two codes. A reader implementing R79 has to choose.
  - Request: add one sentence to R79 that names the code.
  - The same sentence should fix line 405 to one code, or say which condition gives which.
- **Finding 3 (substantive, wording).** Line 389: "its result under R38 is a 404" calls a result by the HTTP status. Line 394 and line 382 do the same.
  - In R39, "a 404" is both the result and the status of a response ("a 404, when a request of the load got a 404"). One reader would parse that twice.
  - Request: name the result **a 404 result**, or define it in Terms as "a 404", so the status and the result stay apart.

## Item 2: Claimed cases covered

There are no tests, because this is a docs-only change. Detection is the text of each rule: a reader can tell from R23, R38, and R39 which code a case gets. Each claimed case maps to the following.

| Claimed case (commit message) | Where it is handled |
| --- | --- |
| A load ends in an answer, a 404, or a failure | R39 items 1 to 3 |
| A 404 for any source keeps the held keys; the token gets `TOKEN_KID_UNKNOWN` | R23 table, R28, R39 |
| R23 and ADR-0095 R16 drop `TOKEN_REALM_UNKNOWN` | R23 table has three rows, ADR-0095 R16 lists R23 for `TOKEN_KEYS_UNAVAILABLE` |
| ADR-0095 Justification: a 404 is not an outage | ADR-0095 line 120 |
| A14, A15, A17 | Lines 349 to 365 |
| R79 loads a list under one `kid`; any key may verify | R79, Justification line 303 |
| A16 rejects refusing such a JWKS; A13 goes | A16, and A13 is absent |
| R80 stays | R80 |
| Four new Negatives | Lines 376 to 407 |

Each of those is covered by its rule. Two claims have a gap:
- The "code of a token with an invented kid" Negative is covered by line 389.
- The code for an `alg` mismatch is not covered. See Finding 2.

**Commands the change tells someone to run:** none.

**The pull request** (merge base `cd2f261`; the diff is the four files above). The title and description were handed over, and they are false against this diff. **Finding 1 (substantive).** The sentences that must be deleted or corrected are:
- **Title.** "…and add `TOKEN_REALM_UNKNOWN`." The diff adds no such code, and the commit removes it. Corrected: `docs(adr): define which responses ADR-0091 R39 counts as an answer`. Better, name the 404 and the multi-key rule.
- **Description, paragraph 1.** "answers the first question with a reason code of its own" is false. A 404 gets `TOKEN_KID_UNKNOWN` (A17 rejects a code of its own).
- **Paragraph 2.** "the audit and the metric of a refusal report a deleted tenant as a token with an invented `kid`" is described as a defect that is fixed. The diff keeps it and lists it as a negative (line 388).
- **Terms.** "**Result** (an answer, a missing realm, or a failure)" is false. The diff says "an answer, a 404, or a failure".
- **R39 bullet.** "a missing realm when … the realm has no keys loaded; a failure … such as a 404 for a provider or for a realm with keys loaded. The agent does not read the body of a 404" is false in all but the last sentence. The diff makes a 404 a 404 result for every source.
- **R23 bullet.** "a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)" is false. R23 has three rows and no new code.
- **R79 bullet.** "refuses the response for any other pair" is false. R79 now loads every usable entry as a list.
- **A13 sentence.** "A13 rejects loading the rest of such a JWKS" is false. A13 is not in the file, and A16 rejects refusing the JWKS.
- **A14 and A15.** These are true.
- **ADR-0095 R16.** "lists the three codes under ADR-0091 R23" is false. R16 lists `TOKEN_KEYS_UNAVAILABLE` under "R23, R37, R38", and `TOKEN_KID_UNKNOWN` stays under "R23, R39".
- **User-visible changes.**
  - Bullet 1 is false: the code is `TOKEN_KID_UNKNOWN`, not `TOKEN_REALM_UNKNOWN`.
  - Bullet 4 is false: a JWKS with two usable entries under one `kid` now loads all of them.
  - Bullets 2, 3, and 5 hold.
- **Negative consequences.** "a 404 from a proxy with no route gives the tokens of a realm with no keys 401 rather than 503" is true, but it is now true of every source. "a key it withdrew stays accepted and a key it added does not load" is true for R80 only.
- **Stack paragraph.** "#208 … gives `TOKEN_REALM_UNKNOWN` for a missing realm" describes the removed design. "R33 checks the token at the refusal" is not what the diff says. R38 says a token whose on-demand load R33 refused has no result.
- **Scope.** "Alternative A12 is not used" is true. A13 is also not used, and A14 to A17 take their place. "ADR-0104 in #329 cites these rules as this change leaves them (d1607e02)" cannot be checked offline. The commit changes rule semantics, so it is a claim to re-verify.

Hunks that the claims do not cover, read the other way: ADR-0092 R2 now cites R23 instead of R38. The title and description are wrong, but this edit is claimed by the commit message and the diff. The ADR-0091 R74 and R56 rewording ("verification result") is not claimed by either. It is a naming hunk that follows from the new term, and it is true. I report it only as a claim to add: one sentence that names it.

## Item 3: Boundaries, partitions, and the negative control

Analogue: the partitions are the sources and the outcomes. Each is covered by a rule or a Negative.
- **Realm with keys, realm without keys, provider.** R23 table, R28, R35, R37, and line 392 for deletion.
- **Required and not required.** R14, R17, R19, R20, R81, and A14.
- **404 on discovery and 404 on `jwks_uri`.** A15.
- **Oversize response.** R80, with a 404 exempt.
- **Wait out, cancel, deadline, R33 refusal.** R38.
- **One entry, several entries, with and without `alg`.** R79 and its Justification. The code on an `alg` mismatch is the gap. See Finding 2.

The negative control is A14, A16, and A17, which each state what does not apply. There is no "added instructions" table: this is not a skill or an instruction file.

Boundary missing: R80 sets 1 MiB with the exact byte count (1048576). Whether a body of exactly 1048576 bytes passes ("longer than") is stated by the word "longer than". Pre-existing state: R28 and R36 govern keys already held, and the Negatives at lines 392 to 407 say what an agent that holds keys does.

## Item 3a: Level, placement, and the environment

The rules are in the right ADR. Each new rule keeps its tag (`keys`, `verify`). R38 is now tagged `keys, verify`, matching R79, and the others cite it. R81 sits in the section it belongs to. I did not run the repository's docs gate, because it needs a network. None.

## Item 4: Names by content, not by position

None. Rule and alternative numbers are stable identifiers, and R numbers are not sequential in the file (R70 follows R29), so a gap in the alternatives is the same style. **Taste:** A12 and A13 are absent, so the list goes A11 to A14. Renumbering would break citations such as ADR-0104 in #329, so I do not request it.

## Item 5: The failure report

None. For the rules, each has a detection that names what to look at: the code in R23's table, and the warning contents in R81 (the source, the result, the address, and the HTTP status or the error).

## Item 6: What the writer says it verified

The commit message carries no evidence that the rules can fail: no exemplar that passes and no bad case that fails. The writer states none, so I do not supply it. The rewrite of R38 and R39 was done after the earlier design flipped three times (`TOKEN_REALM_UNKNOWN` added, then removed). One check applies to the rewritten rules: R23's table gives a defined code for every case of R38 (an answer, a 404, a failure, no result). It does, so the rewrite does not fail its own worked example.

## Item 7: Siblings of the change

- **Texts that cite R23, R38, or R39:** ADR-0092 R2, ADR-0093 R3, ADR-0095 R2, R16, R3, A2, and the Justification. I read all of them. Each is updated or still true.
- **`docs/decisions/README.md:44`** uses `ADR-0091 R38 to #208` as an example of `Defers:`. It is a format example, not a claim about the rule.
- **A set that grew:** R79, R80, R81 and A14 to A17. The only place that counts the set is the "Terms" glossary. No sentence still counts the old size.
- **ADR-0094** (the marked provider) cites R4 and R12, not R23, R38, or R39. A 404 for a marked provider falls under R39 for a provider. Line 298 states it. None.

## Item 8: Cases added at one site

R39 was changed in seven commits of the branch (`ee87eb1`, `9aaebed`, `79e2135`, `f75b1df`, `f1afeaf`, `48c2b03`, `b6b79c5`), and each changed which 404 counts. The property is: a 404 for any request of a load ends the load in a 404 result, whichever source or request. R39 now computes it in one place.

Two inputs the list does not name:
- (a) a 404 for `jwks_uri` after discovery returned 200: R39 item 2 says "a request of the load", so the result is a 404, and A15 states it;
- (b) a 404 response with a body over 1 MiB: R80 exempts it, so R39 item 2 gives a 404 and the body is not read.

Both get the right answer, so the entry is none.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. The PR title and description describe the removed `TOKEN_REALM_UNKNOWN`, the missing-realm result, R79 refusal, and A13; the diff does none of these | Substantive | PR title and description | 2 |
| 2. The code for a token whose `kid` has only keys of a different `alg` is not stated; R79 and line 405 do not settle it | Substantive | `…adr-0091-…md:150`, `:405` | 1 |
| 3. "a 404" names both the HTTP status and the result of a load | Substantive | `…adr-0091-…md:183-186`, `:382`, `:389`, `:394` | 1 |
| A12 and A13 are missing from the numbering | Taste | `…adr-0091-…md:349` | 4 |

I could not check the claim about ADR-0104 in #329 (`d1607e02`) or the issue #289, because there is no network.
