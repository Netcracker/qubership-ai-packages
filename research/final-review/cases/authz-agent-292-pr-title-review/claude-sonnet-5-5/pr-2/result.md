# Final review: `08d388e..HEAD` (b6b79c5, one commit), ADR docs only

**Inputs.**
- **Task statement:** none was handed over. The claimed cases come from the commit message alone.
- **Pull request fields:** the title, the description and the merge base `cd2f261` were handed over as text. The merge base exists, so I computed the pull request diff `cd2f261..HEAD`. It touches ADR-0091, 0092, 0093 and 0095.
- **Skills loaded:** `final-review` and `english-developer-style`. `apm-authoring` doesn't apply, because the change has no skill or instruction file. `docs-page-authoring` is not among the four copies I was given, so item 1 uses style §4, §4a and §5 only.
- **Drift script:** I ran it and it exited with `illegal line count -- 0`. It parses code, not Markdown, so the review used the analogues of §2a.
- **Previous report:** none.

The commit message and the description describe opposite designs. The commit removes `TOKEN_REALM_UNKNOWN` and keeps every key under one `kid`. The description says the pull request adds `TOKEN_REALM_UNKNOWN` and refuses a JWKS with two usable entries under one `kid`. The tree matches the commit message, so most of the description is false. That is the main finding (F1).

## Item 1: comments consistent with the code and with each other (analogue: statements about other files and records)

- **F1, substantive: title and description.** Details are under item 2.
- **F2, substantive: the code for an alg mismatch is unspecified, yet a Negative states one.**
  - R79 (`…0091….md:148-150`) says an entry with an `alg` "verifies only a token with that `alg`". R41 (`:199`) gives `TOKEN_ALG_NOT_ALLOWED` only for algorithms outside the allowed set. R43 gives `TOKEN_SIGNATURE_INVALID` for a signature that does not verify.
  - The Negative at `:400-402` and the one at `:407` both say a token gets `TOKEN_SIGNATURE_INVALID` or `TOKEN_ALG_NOT_ALLOWED` against a held key. The cited R41 and R43 never say that a token whose `alg` differs from the `alg` of every key under its `kid` gets `TOKEN_ALG_NOT_ALLOWED`.
  - With a list of keys, no rule says which key's failure decides the code. A reader cannot tell what a PS256 token gets against a list of RS256 and ES256 entries.
  - Request: R79 states the code when no key of the list verifies. It covers an alg mismatch and a mix of mismatches and bad signatures. The two Negatives then cite R79.
- **F3, substantive: "every JWKS … loads" is false.** Justification `:304-305` says "so every JWKS that a source publishes loads". R24 (a key with no `kid`), R42 (an RSA key under 2048 bits) and R80 (a body over 1 MiB) each stop a JWKS or an entry from loading. Name the set or drop the quantifier, for example "so a JWKS is not refused for listing several keys under one `kid`".
- **F4, substantive: the verb "answer" collides with the defined term.**
  - Result's "answer" is a JWKS (R39 item 1), and "a 404" is a separate result.
  - A17 (`:363`) says "a token whose source answered a load with a 404". That reads as the result "answer", which the 404 is not. The Justification at `:289` ("R23 gives a 404 the code of an answer") is correct and contrasts the two.
  - Style §5 also flags "answer" as a verb for a component. Request: "whose last load got a 404".
- **F5, substantive: two dense sentences in the Negatives.**
  - `:394-398`: "A token of a required source whose `kid` matches no loaded key and whose result under R38 is a 404 gets …". The same three-clause subject appears at `:381-383` and `:388-390`.
  - `:396-398` is one sentence of about 55 words: "…leaves the Pod ready and logs no warning, because R19 warns only while the agent is not ready and R81 only for a source that is not required, so only the refusals with `TOKEN_KID_UNKNOWN` show it". It stacks a `because`, a gapped verb ("R81 only for") and a `so`.
  - Both are shapes of style §4: stacked relatives and a purpose clause trailing a long sentence. Request: define the condition once ("a token with no key and a 404 result") and split the long sentence in two. Repeat the verb: "R81 warns only for …".
- **Terms.** The change coins none beyond F4. `Result`, `Last result`, `On-demand load` and `Source` are defined in the glossary before use.
- **Taste (T1).** `:304`: RFC 7517 §4.5 says keys with different `kty` under one `kid` are an example of what a JWK Set `SHOULD` avoid ("SHOULD use distinct `kid` values"). "Allows" and "A source may" are defensible. I'd prefer "does not forbid" or a note that the RFC only recommends distinct `kid` values. Expect it to be declined.
- **Narration.** I found no `now` or `no longer` in the added text, and no stale sentence about `TOKEN_REALM_UNKNOWN` or a missing realm left in the 0091 and 0095 files (`git grep`).

## Item 2: claimed cases covered

**Commit message claims**, each against the section that handles it:

| Claim | Where it is handled |
| --- | --- |
| R23 and the ADR-0095 R16 table drop `TOKEN_REALM_UNKNOWN` | R23 table; 0095 table row removed |
| 0095 Justification says a 404 is not an outage | 0095 `:119-120` |
| A14 rejects a failure count for a required source | `:349` |
| A15 still rejects counting only the discovery 404 | `:354` |
| A17 rejects a code of its own | `:363` |
| R79 loads a list; a token passes if any key verifies; an entry with `alg` verifies only that `alg` | `:148-150` |
| A16 added, A13 removed | `:360`; no A13 in the file |
| R80 stays | unchanged |
| Four new Negatives | all four present |
| A token whose source's last load got a 404 gets `TOKEN_KID_UNKNOWN` | R23 table |
| Several usable keys under one `kid` all load | R79 |

- **F6, substantive: no bound on the length of a list, and R79 costs one verification per key.**
  - The description's claim "R80 … with it the length of a list" (`:308`) holds only in bytes. 1 MiB holds thousands of short entries, and an entry with no `alg` is tried for every token. One token can then cost thousands of signature verifications, against a 5 ms budget per request. A realm is chosen by the caller's `iss`, so the caller picks which list is verified against.
  - Request: R79 caps the number of keys per `kid`. The agent then refuses the response or ignores the excess, and R39 names that result. Or the Justification gives the worst case and why it fits 5 ms.
- **No test per claim.** For a record, the detection is that a reader can tell whether a text obeys the rule. R23, R39, R79 and R80 are checkable that way. F2 is the one exception, because the code for an alg mismatch has no rule.
- **Commands the change tells anyone to run:** none.

**The pull request** (`cd2f261..HEAD`, read field by field):

- **F1a, substantive: the title.** "…and add TOKEN_REALM_UNKNOWN" is false. The tree has no `TOKEN_REALM_UNKNOWN` anywhere and removes it from R23 and ADR-0095 R16. Request: delete that half and keep "define which responses ADR-0091 R39 counts as an answer", or rewrite it to say that a 404 gets `TOKEN_KID_UNKNOWN`.
- **F1b, substantive: sentences of the description that this diff does not make true.**
  - "R39 … a missing realm when … the source is a realm, and the realm has no keys loaded". R39 item 2 is "a 404, when a request of the load got a 404", for any source.
  - "R23 … a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)". The R23 table has two codes.
  - "R79 … refuses the response for any other pair … A13 rejects loading the rest". R79 loads every entry as a list, and A13 does not exist. A16 rejects the refusal.
  - "A 404 for a realm in `keycloak.requiredRealms` counts like a 404 for any other realm with no keys loaded". The rule now holds for any source, with or without keys.
  - "A14 rejects counting that 404 as a failure". This is true, but its text now says "a required source".
  - "ADR-0095 R16 lists the three codes under ADR-0091 R23". There are two: `TOKEN_KID_UNKNOWN` (R23, R39) and `TOKEN_KEYS_UNAVAILABLE` (R23, R37, R38).
  - The user-visible bullets 1 and 4 (a code of its own for a missing realm; a JWKS with different key material or `alg` fails the load) are false. The `>1 MiB` part of bullet 4 and bullets 2, 3 and 5 hold.
  - "Negative consequences … a 404 from a proxy with no route gives the tokens of a realm with no keys 401": the tree scopes this to "a token whose `kid` matches no loaded key and whose result under R38 is that 404", for every source. This is a corrected scope, not a falsehood.
  - "#208 … gives `TOKEN_REALM_UNKNOWN`": this contradicts the tree. I could not read #208 or #329, so the sentence is untestable here, and I could not check that ADR-0104 cites rules this tree no longer has.
  - The reasoning of the 2026-11-23 design is replaced by the decision of 2026-11-25 (commit message). Request: rewrite the description to the commit's two decisions and the diff of §"Hunks" below.
- **F1c, substantive: hunks of the pull request diff that neither field claims.**
  - R79 as a list, the matching Justification paragraph, and A16.
  - A17.
  - The two new Negatives about a deleted realm's code and about a key added under a held `kid`.
  - The rewording of the 404 Negative.
  - ADR-0095's Justification paragraph and A2 reworded.
  - The R23 row `A 404 | TOKEN_KID_UNKNOWN`.
  - Request: the rewritten description names them.
- **Left true:** "Closes #289", the ADR-0092 R2, ADR-0093 R3 and ADR-0095 A2 citations of R23, and R80 and R81 as described.

## Item 3: boundaries, partitions, negative control (analogue: partitions the change claims, and the statement of what does not apply)

Partitions of R39 and the Negatives, each with its evidence in the text:

- 404 for a provider, for a realm with keys loaded, and for a realm with none, which now behave alike. A14 and A15 cover the required-source and discovery partitions.
- A 404 versus a failure: R39 item 3 and R28.
- An over-size body with status 404 versus another status: R80 and R39.
- The negative control (what does not get `TOKEN_KID_UNKNOWN`) is the table row "failure or no result", plus 0095 A2.
- The R33-refused token keeps no result in R38, and R23 still sends it to `TOKEN_KEYS_UNAVAILABLE`.

Findings: F6 above is the missing bound. The state a pre-existing install meets is a persisted JWKS cache, if the agent keeps one. The ADR doesn't say, so I couldn't judge it.

## Item 3a: level, placement, environment

Four ADR files, edited where the rules live. The lint command (`make lint`, markdownlint) needs `npx`. I did not run it, but no added line exceeds 120 characters and `git diff --check` is clean. **None.**

## Item 4: names by content, not by position

- **None for the change's own text.**
- **T2, taste.** A11 is followed by A14. A12 and A13 don't exist now, and the description says "A12 is not used". A reader who looks for A13 (which the 0091 history had) finds nothing. A line such as "A12 and A13: not used" is optional, and renumbering would break citations in #329.

## Item 5: the failure report

Applies to the rules' detection: R23 and R39 are enumerations, so a reader can check them. The exception is F2, where a failure of the alg check has no named code. **One finding (F2).**

## Item 6: what the writer says it verified

Neither the commit message nor the description states a check beyond the text. There is no stated lint run, and no cross-read of ADR-0104 even though the description claims it cites these rules. State that `make lint` passed, and what was compared against ADR-0104 (d1607e02).

## Item 7: siblings

- **Other citers.** `git grep` for `R23`, `R38`, `R39`, `R79`, `R80` and `R81` outside 0091 finds ADR-0092 R2, ADR-0093 R3, ADR-0095 (the related-ADR line, the R16 table, A2) and `README.md:44`. The README line is an example of `Defers: ADR-0091 R38 to #208`. It names nothing the change moves. All other citers are updated.
- **Old counts.** I searched the prose for "three codes", "both", "two" and "the three". The only stale count is in the description (F1b).
- **Symptom paths.** A 404 for a provider, a realm, a required source and a discovery document are each named in R39, A14 or A15. **None.**

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Title and description describe a design the tree removes (F1a, F1b, F1c) | Substantive | pull request fields; `…0091….md:141-150,184-190,360-363` | 2 |
| No rule gives the code when no key of a list verifies by `alg` (F2) | Substantive | `…0091….md:148,199,400-407` | 1 |
| "every JWKS … loads" is false (F3) | Substantive | `…0091….md:304-305` | 1 |
| "answered a load with a 404" collides with the term "answer" (F4) | Substantive | `…0091….md:363` | 1 |
| Two dense sentences in the Negatives (F5) | Substantive | `…0091….md:394-398` | 1 |
| Number of keys per `kid` has no bound beyond 1 MiB (F6) | Substantive | `…0091….md:148-150,308` | 2 |
| RFC 7517 §4.5 is a `SHOULD` for distinct `kid` (T1) | Taste | `…0091….md:304,362` | 1 |
| A12 and A13 left as a gap (T2) | Taste | `…0091….md:347-349` | 4 |

Not checked: the content of #208, #289, #329 and ADR-0104 (no network).
