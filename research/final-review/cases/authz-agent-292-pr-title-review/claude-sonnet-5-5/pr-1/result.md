# Final review of `08d388e..HEAD` (b6b79c5)

**Inputs.** The change is one commit that edits four ADR files, so I used the no-code analogues of §2a and did not run `comment-drift.py`. I loaded `apm-authoring` and `english-developer-style` (§4, §4a). I did not load `test-authoring`, because the change has no tests.

No task statement was handed over, so the claimed cases come from the commit message. No previous report exists.

The caller gave the title, the description and the merge base `cd2f261`. The pull request diff is `cd2f261..HEAD`, four files, and it is where I read the title and the description. Both describe the design that this commit reverses.

## Item 1: Comments consistent with the code and with each other

I read every statement the changed files make about another rule or file. I checked the cross-references R23, R37, R38 and R39 in ADR-0092 R2, ADR-0093 R3 and ADR-0095 (the file list, the R16 table, the Justification and A2). I also checked the glossary against R23, R28, R36, R38, R39, R79, R80 and R81, and the Justification, A14 to A17 and the Negatives against those rules. Four findings.

1. **Substantive: the title and the description of the pull request claim a design this diff does not make.** The diff from `cd2f261` contains none of the following, and each is false.
   - The title says it adds `TOKEN_REALM_UNKNOWN`. `git grep TOKEN_REALM_UNKNOWN` finds nothing, and R23 has two codes.
   - The description says R39 yields "a missing realm" as a result. R39 has an answer, a 404 or a failure.
   - It says R79 "refuses the response for any other pair" and that "A13 rejects loading the rest". R79 loads all usable entries under one `kid`, and A16 rejects the refusal. A12 and A13 no longer exist.
   - It says the Result term is "an answer, a missing realm, or a failure", where the glossary says "an answer, a 404, or a failure".
   - It says R38 gives "a token whose realm got a 404 …" the new code. User-visible bullets 1 and 4 are false in the same way.
   - It says A14 and A15 are "as `main` has it" and that a 404 for a required realm "counts like a 404 for any other realm with no keys loaded". That holds only as a 404 result, not a missing realm.
   - It says the Negatives are the old ones. The first and fourth named costs are the old ones. The code of a deleted realm's tokens, a source returning a refused response, and a key added under a held `kid` are different now.
   - It says the keys code in #208 "gives `TOKEN_REALM_UNKNOWN`". The ADRs no longer define that code.
   - It dates the architect's approval to 2026-11-23, while the commit message dates the decision to 2026-11-25.

   Request: rewrite the title and the description from `cd2f261..HEAD`. The title should say what R23, R38, R39, R79, R80 and R81 now do, with no new code. The user-visible list should be:
   - A 404 for any source gives `TOKEN_KID_UNKNOWN`.
   - Several usable keys under one `kid` all load.
   - A response other than a 404 whose body is longer than 1 MiB fails the load.
   - A token that waited for a load gets the result stored during the wait.
   - A source that is not required and whose result is not an answer logs one warning.

   Drop the sentences on `TOKEN_REALM_UNKNOWN`, A12 and A13.

2. **Substantive: the Negatives cite R41 for a code that no rule gives.**
   - Lines 401 and 407 say a token signed by a key added under a held `kid` gets `TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID`, citing R41 and R43.
   - R41 gives `TOKEN_ALG_NOT_ALLOWED` only for an `alg` outside the accepted set. R79 says an entry with an `alg` "verifies only a token with that `alg`", but no rule says what a token gets when no key under its `kid` accepts its `alg`.
   - A reader cannot tell whether a PS256 token against a list holding only an RS256 entry gets R41's code or R43's.
   - Request: state the code in R79, or give R43's `TOKEN_SIGNATURE_INVALID` in that sentence. Then make both Negatives say the same thing.

3. **Substantive: the sentence in R38 on a wait that ends early has to be parsed twice.**
   - Line 180 reads "A token whose wait of R71 runs out, or whose request is canceled or reaches its deadline, before the load ends is checked at that moment." The sentence does not say what "checked" means.
   - The sentence also sits after "with two exceptions", and the exceptions are the on-demand-load rule and the R33 refusal, so the count looks off.
   - Request, unpacked: "A token whose wait of R71 ends before the load does, or whose request is canceled or reaches its deadline before then, stops waiting and takes the code of the results stored so far, so it has no result unless a load stored one after its on-demand load started." Make the count agree: "with three exceptions", or fold this sentence into the first exception.

4. **Taste: the answers that A15 and the participants cite are not recorded.**
   - A15 says it "reverses the answer … of 2026-11-16", and the commit message cites the architect's decision of 2026-11-25.
   - "Participants and approvers" names only the questionnaire of 2026-11-03.
   - ADR-0092 records its 2026-11-23 agreement in that section, so the same would help here. Expect this to be declined.

**Terms.** The change defines **Result** and **Last result** in the glossary, before any rule uses them, so they have a source. The verb "stores" is new, but it is defined by that glossary entry. R56 and R74 were renamed "verification result" to avoid a clash. R62 and line 224 keep "result of the verification" and "result of the M2M test", and each carries a qualifier, so I did not file them. No coinage found.

## Item 2: Claimed cases covered (analogue: the section that handles each case)

| Case claimed in the commit message | Where it is handled |
| --- | --- |
| A load ends in an answer, a 404 or a failure | Glossary, R39 |
| A 404 for any source keeps the keys | R28, R39, Justification |
| A token whose `kid` matches no loaded key gets `TOKEN_KID_UNKNOWN` after a 404 | R23 table |
| R23 and the ADR-0095 R16 table drop `TOKEN_REALM_UNKNOWN` | R23 and the table; `git grep` finds the name nowhere |
| ADR-0095 Justification says a 404 is not an outage | The edited paragraph |
| R79 loads all usable entries under one `kid`, and any key may verify | R79, Justification |
| A16 rejects the refusal, and A13 goes | A16; A13 is absent |
| R80 stays | R80, unchanged |
| A14, A15 and A17 | A14, A15 and A17 present |
| Negative costs 1 to 4: the code of a deleted realm's tokens, a 404 that gives 401 rather than 503, no warning for a 404 after keys, a key added under a held `kid` | The four Negatives. The fourth also gets the R80 bullet |

There are no commands to run. Hunks beyond the claim: the "verification result" renames of R56 and R74, and R28's "when a load ends in an answer". The commit message does not claim them, but they follow from the new term. Under the pull request text (finding 1) these hunks are unclaimed too, and finding 1's rewrite should claim them in one sentence.

## Item 3: Boundaries, partitions and the negative control (analogue: genres, modes, and what does not apply)

Partitions: an answer, a 404, a failure and no result in R23; a provider and a realm; a required and a non-required source; a 404 for a realm with keys and one without.
- The Negatives name the cases that go wrong, and A14, A15, A16 and A17 serve as the controls.
- The case "an R80 refusal with a 404 body larger than 1 MiB" is stated: the 404 is not refused and its body is not read.
- Finding 2 is the one gap: R79 gives no code when no key under the `kid` accepts the `alg`.
- Pre-existing state: `internal/token/keys/fetch.go:138` still fails a load for two different keys under one `kid`. Under `docs/decisions/README.md` a Proposed record leaves code that no change has moved as it is, so this is not a finding. The #208 stack has to move it.

Not a skill or an instruction file, so no table of added instructions.

## Item 3a: Level, placement and the environment

The rules sit in ADR-0091, and the cross-references in ADR-0092, ADR-0093 and ADR-0095 sit with their records. Rule numbers R79 to R81 are out of order under their topics, which `docs/decisions/README.md` allows because numbers are never reused. A12 and A13 are unused, which the same README tolerates. None.

## Item 4: Names by content, not by position

New headings and references name rules and alternatives by number, as the other records do, and the prose names things by content. None.

## Item 5: The failure report

Rule detection: "A rule the artifact states with no way for a reader to tell whether a text obeys it". R39 is checkable (a 404 for any request of the load), R23 is a table, and R81 says what the warning names. R38's early-end sentence is the weak one (finding 3). None beyond finding 3.

## Item 6: What the writer says it verified

The commit message carries no evidence for the new rules, such as a run against the code or a worked example. The claimed behavior has no code yet, since the keys code is in #208. The report says so rather than treating it as a finding.

## Item 7: Siblings of the change

- Every record that cites `ADR-0091 R23`, `R37`, `R38` or `R39` is updated: ADR-0092 R2, ADR-0093 R3 and ADR-0095 (the list, the R16 table, the Justification and A2). The `README.md:44` example of `Defers: ADR-0091 R38` still holds, because R38 exists.
- Sentences that count the codes under R23 ("the three codes") no longer exist, and `git grep` finds no leftover.
- R20, R35, R36 and R37 still read true after a 404 is a non-failure.
- The R81 warning names the source and the address, and R75 covers a realm name taken from an unverified `iss`. I did not file a quoting finding.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The pull request title and description claim `TOKEN_REALM_UNKNOWN`, a missing-realm result, a refusing R79, A13, and a 2026-11-23 approval, none of which the diff holds | Substantive | pull request title and description | 1 |
| The Negatives cite R41 for a code no rule gives, and R79 has no code for a token whose `alg` no key accepts | Substantive | `20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:401`, `:407`, `:148` | 1 |
| The R38 sentence on a wait that ends early is dense, and "two exceptions" miscounts | Substantive | `20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:178-182` | 1 |
| The 2026-11-16 answer and the 2026-11-25 decision are not in Participants | Taste | `20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:14`, `:358` | 1 |

The drift script was not run, because the change has no code. I could not read the description's link to #208, #329 and ADR-0104, so I did not check the claims about them.
