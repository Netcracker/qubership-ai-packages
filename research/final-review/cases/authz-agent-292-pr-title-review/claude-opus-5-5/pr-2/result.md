# Final review: `08d388e..HEAD` (b6b79c5, docs(adr): drop TOKEN_REALM_UNKNOWN and keep every key under one kid)

**Inputs.** No task statement was handed over, so the claimed cases come from the commit message alone. The pull request title, the description, and the merge base `cd2f261` were handed over, and the base is in this repository, so the PR diff is `cd2f261..HEAD`. The change has no code: it edits two ADR pages, ADR-0091 and ADR-0095. I filled the form through the analogues in §2a. The doc-comment skill is replaced by the developer-style skill. `docs-page-authoring` is not among the skills supplied, so it was not loaded. `apm-authoring` covers skills and instruction files, which this change does not touch. I ran the drift script (`comment-drift.py 08d388e HEAD`). It printed nothing, because Markdown has no members for it to parse.

## Item 1: comments consistent with the code and with each other
*Analogue: statements one file makes about another, and statements between rules of one record.*

**1a. Substantive: R79 does not say which code a token gets when no key of its list verifies it.** `ADR-0091:148-150` says that a key from an entry with an `alg` "verifies only a token with that `alg`". It does not say what a token gets when every key under its `kid` has an `alg` other than the token's, or when the list mixes such keys with keys that fail the signature.
- The Negatives answer with "`TOKEN_SIGNATURE_INVALID` or `TOKEN_ALG_NOT_ALLOWED`" at `:401` and `:407`, and give no criterion for choosing between them.
- The verifier on `main` returns `TOKEN_ALG_NOT_ALLOWED` when the key named by the `kid` does not accept the `alg` (`internal/token/verify/verify.go:283-285`).
- ADR-0095 R16 maps `TOKEN_ALG_NOT_ALLOWED` only to ADR-0091 R41 (`ADR-0095:96`), and R41 covers only algorithms outside the allowed set.

An implementer cannot tell which code a PS256 token gets against a list of RS256 entries. The code is user-visible: it goes to the audit and to the metric.

**Request:** R79 states the code. One option: `TOKEN_ALG_NOT_ALLOWED` when no key of the list accepts the token's `alg`, and `TOKEN_SIGNATURE_INVALID` otherwise. The ADR-0095 R16 row for that code then adds R79.

**1b. Substantive (wording, a sentence read twice): the result named "a 404" makes sentences circular.** The change gives the result of R39 the same name as the HTTP status, so two sentences read as tautologies:
- A14, `:350`: "under which a 404 for any source is a 404 rather than a failure".
- A15, `:354`: "Count only a 404 of the discovery document of R4 as a 404".

**Request:** write the result out where the status is also meant. For example: "under which a 404 for any source ends the load in the result *a 404*, not in a failure", and "Count only a 404 of the discovery document as ending the load in a 404". Another option is to give the result a name of its own in Terms (`:69`) and in the R23 table (`:144`).

**1c. Substantive (wording, a new fact spliced into a sentence that already worked; `english-developer-style` §4).** At `:288-289` the sentence reads: "…because a 503 after an answer would report an outage that did not happen, and R23 gives a 404 the code of an answer (R23, R38, R39)". The added clause reads as a second reason for the same choice, when it actually states a separate fact.

**Request:** split it: "…an outage that did not happen (R23, R38). A 404 stored during the wait counts the same way, because R23 gives it the code of an answer (R39)."

Every other cross-reference agrees with the rule it cites: ADR-0095 at `:23`, `:100`, `:108`, `:119-121`, and A2 at `:130`; ADR-0092 R2; ADR-0093 R3. The remaining mention of "missing realm" is A17 (`:363`), which rejects that code.

## Item 2: claimed cases covered
*Analogue: the section of the record that handles each case.*

**Commit message.** Each claim maps to a section:

| Claim | Where it is handled |
| --- | --- |
| A load ends in an answer, a 404, or a failure | `:69`, R39 `:183-190` |
| A 404 keeps the held keys | R28 `:159`, `:294` |
| A token whose `kid` matches no loaded key gets `KID_UNKNOWN` after a 404 | R23 table `:144` |
| `TOKEN_REALM_UNKNOWN` is dropped from R23 and from ADR-0095 R16 | R23 table, ADR-0095 `:100` |
| The ADR-0095 Justification says a 404 is not an outage | ADR-0095 `:119-121` |
| A14, A15, A17 | `:349`, `:354`, `:363` |
| A13 is removed | it is gone |
| R79 loads a list under one `kid`, and the `alg` of an entry restricts it | `:148`; finding 1a applies |
| A16 | `:360` |
| R80 stays | `:151` |
| The four new Negatives | `:381`, `:388`, `:394`, `:400` |

Read the other way, the commit has no hunk that its message does not claim.

**The pull request** (`cd2f261..HEAD`). This is substantive. The title and most of the description still describe the previous design.

- **Title:** "and add TOKEN_REALM_UNKNOWN" is false. **Request:** "docs(adr): define which responses ADR-0091 R39 counts as an answer, and give a 404 the code of an answer".
- **Paragraph 1:** "answers the first question with a reason code of its own" is false, since A17 rejects such a code. **Request:** "answers the first question: a 404 is a result of its own that gets `TOKEN_KID_UNKNOWN`".
- **Paragraph 2:** "the audit and the metric … report a deleted tenant as a token with an invented `kid`" is true of `main`, but the paragraph presents it as a defect this change fixes. The change keeps it: see the Negative at `:388`. **Request:** delete that clause, or say the change keeps it as a cost.
- **Terms:** "(an answer, a missing realm, or a failure)" should read "(an answer, a 404, or a failure)".
- **R39 bullet:**
  - "neither R79 nor R80 refuses" should read "R80 does not refuse".
  - The "missing realm" item should read "a 404 when a request of the load got a 404".
  - In the failure item, delete "such as a 404 for a provider or for a realm with keys loaded".
- **R23 bullet:** it should read "an answer or a 404 gives `TOKEN_KID_UNKNOWN`, and a failure or no result gives `TOKEN_KEYS_UNAVAILABLE`".
- **R79 bullet:** false. **Request:** "R79 loads the usable entries under one `kid` as a list. A token passes when any key of the list verifies it, and an entry with an `alg` verifies only a token of that `alg`. A16 rejects refusing such a JWKS."
- **The paragraph on required realms:** "with no keys loaded" should read "for any source". "ADR-0095 R16 lists the three codes" should read "the two codes".
- **User-visible bullets:**
  - The first bullet (`TOKEN_REALM_UNKNOWN`) is false. **Request:** "A token whose source answered its last load with a 404, a provider or a realm with keys loaded included, and whose `kid` matches no loaded key gets 401 and `TOKEN_KID_UNKNOWN` instead of 503 and `TOKEN_KEYS_UNAVAILABLE`."
  - The fourth bullet is false about duplicate `kid` entries. **Request:** "A JWKS that lists several usable keys under one `kid` loads all of them; a key whose entry names an `alg` verifies only tokens of that `alg`. A response other than a 404 whose body is longer than 1 MiB fails the load."
- **Negatives paragraph:** "the tokens of a realm with no keys" should read "a token of any source whose `kid` matches no loaded key". It does not list the three new costs (`:388`, `:394-399`, `:400-402`). **Request:** add one sentence for each.
- **#208 paragraph:** "#208 … gives `TOKEN_REALM_UNKNOWN` for a missing realm" now contradicts the record. **Request:** name it as follow-up; see item 7.
- **Scope:** "Alternative A12 is not used" should read "A12 and A13 are not used". "(d1607e02)" names a state this commit has replaced; see item 7.
- **Read the other way** over `cd2f261..HEAD`, with the title and description as the claims, these hunks are claimed by no sentence or are claimed with the opposite meaning: R79 `:148-150`, A16, A17, the 404 sentence of the ADR-0095 Justification, and the Negatives at `:388`, `:394-402`. The corrected sentences above cover each of them.

There is no command line to list.

## Item 3: boundaries, partitions, and the negative control
*Analogue: the partitions the change claims.*

The partitions are covered:
- source kind (a provider, a required realm, a realm that is not required);
- held keys (none or some);
- the request that got the 404 (discovery or `jwks_uri`, in A15);
- how a token reaches its result (waited, canceled, refused by R33).

The control is stated: a failure still gives `KEYS_UNAVAILABLE`.

**3a. Substantive: the limit of 1 MiB does not bound the work of one request.** The Justification at `:308-309` says that R80's 1 MiB bounds "the length of a list". R79 says "whatever their number" and sets no limit of its own. The work in question is a request that carries a token with a bad signature. Such a token is not cached (R60) and never waits or loads (R32). It tries every key of the list under its `kid`, and the caller chooses that `kid`.

The other limit on the same work is the 5 ms budget per request in `AGENTS.md`, and 1 MiB is far past it:

| Key type | Size of one JWK | Keys under one `kid` in 1 MiB | Cost of a full pass |
| --- | --- | --- | --- |
| ES256 | about 150 B | about 7000 | about 0.2–0.5 s |
| RS2048 | about 420 B | about 2500 | about 40–75 ms |

These are my estimates, not measurements. The list comes from a configured source, not from the caller, but the caller can make every request repeat the full pass. The record neither bounds that cost nor accepts it.

**Request:** a limit on the keys under one `kid` sized to the 5 ms budget, with a refused load beyond it. Otherwise, delete "and with it the length of a list" and state the cost in the Negatives.

**Pre-existing state:** the existing verifier and its PR stack; see item 7.

## Item 3a: level, placement, and the environment
None. The rules stay in their records, and the cross-references point to the rule that owns each code. The Markdown gate (`make lint` runs `npx markdownlint-cli2`) needs the network, so it was not run. The only lines over 120 characters are the existing link lines.

## Item 4: names by content, not by position
None. I checked the headings, the alternative labels A14–A17, and the rule references. The numbering gaps at A12 and A13 keep the labels stable, and the PR text records them (see item 2).

## Item 5: the failure report
None. Every rule that names a refusal names its code, except the case in finding 1a.

## Item 6: what the writer says it verified
The change states no evidence that its rules fail on a bad case. There is no worked JWKS and no run of the stacked code against the new R39 or R79. The commit message cites only the architect's decision of 2026-11-25, and I could not check that decision.

## Item 7: siblings of the change
**7a. Substantive: the code that implements these rules contradicts them, and the PR text does not name the follow-up.**
- `internal/token/verify/verify.go:180-185`: `KeyFinder.Lookup(kid) (keys.Key, bool)` returns one key per `kid`, and `check` (`:280-290`) verifies against that single key. R79, which is tagged `verify`, now requires a list.
- The description says #208 (e759672a) gives `TOKEN_REALM_UNKNOWN`, which R23 no longer has. That commit is not in this repository, so I could not read it.
- The description says ADR-0104 in #329 cites these rules as d1607e02 left them. This commit changes R39, R79, and the alternatives, A13 included, so that citation may now be stale. The commit is not in this repository either.

**Request:** a sentence in the description naming each of the three as follow-up.

`docs/decisions/README.md:44` is an example and needs no change.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| R79 leaves the code of a token whose `alg` no key of the list accepts undecided (SIGNATURE_INVALID or ALG_NOT_ALLOWED) | Substantive | `ADR-0091:148`, `:401`, `:407`; `ADR-0095:96` | 1 |
| The result named "a 404" makes A14 and A15 read as tautologies | Substantive | `ADR-0091:350`, `:354` | 1 |
| A new fact is spliced into the Justification sentence on results stored during a wait | Substantive | `ADR-0091:288` | 1 |
| The PR title and description still claim `TOKEN_REALM_UNKNOWN`, the R79 refusal, A13, and three codes in R16, and omit the new 404 behavior and costs | Substantive | PR title and description | 2 |
| R80's 1 MiB does not keep the per-request pass over one `kid`'s list within 5 ms; R79 sets no limit | Substantive | `ADR-0091:148`, `:308` | 3 |
| The single-key `KeyFinder` in the verifier, #208, and ADR-0104 in #329 contradict the new rules, and no follow-up is named | Substantive | `internal/token/verify/verify.go:180`; PR description | 7 |

Checks not done: `markdownlint-cli2` needs the network, and commits e759672a and d1607e02 are not in this repository.
