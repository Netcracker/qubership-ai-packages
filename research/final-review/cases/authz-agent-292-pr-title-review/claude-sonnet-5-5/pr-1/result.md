# Final review: `08d388e..HEAD` (one commit, `b6b79c5`)

**Inputs.**
- **Diff read:** I read both `08d388e..HEAD` and the pull request diff `cd2f261..HEAD`.
- **Claimed cases:** no separate task statement was handed over, so I took them from the commit message.
- **Pull request text:** the title and description were handed over, and the merge base is `cd2f261`, which this repository has.
- **Previous report:** none exists.
- **Skills:** I loaded no other skill. I did not open `english-developer-style` or `apm-authoring` as separate files, and I applied item 1's wording checks from `final-review` §2 directly.
- **Analogue used:** the change is docs only, two ADR files. I used the §2a analogue under every item. I did not run the drift script, because there are no members to parse.

**Main result.** The commit reverses the pull request's own design, and the title and description were not updated. At `HEAD`, against `cd2f261`:
- `TOKEN_REALM_UNKNOWN` appears nowhere in the tree (`git grep` finds no hit).
- R79 loads every entry under one `kid` instead of refusing the response.
- R80 is unchanged.
- A16 and A17 are new, and A13 is gone.

## Item 1: Comments consistent with the code and with each other

I checked every statement the two ADRs make about each other and about their own rules.

- **Self-consistent:**
  - The R23 table, R38, and R39 agree on three results, and "a 404" is used the same way in the glossary, R23, and R39.
  - R28 ("only when a load ends in an answer without it") agrees with R39.
  - The Justification paragraphs, A14 to A17, and the Negatives cite rules that say what they claim.
  - ADR-0092 R2, ADR-0093 R3, ADR-0095 R16, and ADR-0095 A2 cite R23 where the code is now defined.
- **Terms:** "result", "last result", and "required source" are defined once in the glossary before use, and "404" is the field's word. No coinage found.
- **No narration:** I found no `now`, `no longer`, or `used to` in the added rule text.

Findings:

1. **R79 gives no code for a key that an `alg` excludes** (`...adr-0091-...md:148-150`, substantive).
   - **Sentence:** "a key from an entry with an `alg` verifies only a token with that `alg`".
   - **What a reader gets wrong:** the text never says what a token gets when its `alg` matches no key of the list. The Negatives say `TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID`. R41 reserves `TOKEN_ALG_NOT_ALLOWED` for algorithms outside the allowed set, and R43 gives `TOKEN_SIGNATURE_INVALID` for a signature that does not verify. A PS256 token against a list holding only an RS256-listed key fits either reading, so a test cannot be written from the text.
   - **Request:** state the code for "no key of the list has this `alg`", and for "keys have this `alg` but none verifies", in R79 or in R41 and R43.
2. **The R80 Negative repeats the new bullet before it** (`:403-408`, taste).
   - It restates the keep-held-keys and held-`kid` outcome that the bullet at `:400-402` already gives.
   - I prefer merging them. The author may decline.

Pull request text, as read under item 2.

## Item 2: Claimed cases covered

**Analogue:** the cases are the claims of the commit message and of the pull request text, and the covering "test" is the section that makes each true.

Commit message claims, each checked against the diff:

| Claim | Where it holds |
| --- | --- |
| R23 and the ADR-0095 R16 table drop `TOKEN_REALM_UNKNOWN` | R23 table; ADR-0095 table row removed |
| ADR-0095 Justification says a 404 is not an outage | ADR-0095, paragraph at `:119-121` |
| A14, A15, A17 | `...0091...md:349-365` |
| R79 loads a list, a token passes when any key verifies, an entry with an `alg` verifies only that `alg` | R79 |
| A16 rejects refusing such a JWKS; A13 goes | A16 added; A13 absent from `HEAD` |
| R80 stays | R80 unchanged |
| Four Negatives | `:386-402`, plus the R80 bullet |
| Both user-visible changes | R23, R39, R79 |

No command is told to run.

Findings, all about the pull request text (the commit message is correct):

3. **The title is false** (substantive).
   - **Title:** "define which responses ADR-0091 R39 counts as an answer, and add TOKEN_REALM_UNKNOWN".
   - **What this diff does:** it adds no `TOKEN_REALM_UNKNOWN`. The code appears nowhere in the tree.
   - **Request:** the title with the false part deleted, such as `docs(adr): define which responses ADR-0091 R39 counts as an answer`. That part holds, because R39 and the glossary define the three results.
4. **The description's claims about this diff are false** (substantive). The request is to rewrite each sentence to what the diff does, or delete it:
   - "answers the first question with a reason code of its own, and removes R8". This diff adds no code. R8 is untouched by it.
   - "the glossary names a Result as an answer, a missing realm, or a failure". The glossary says "a 404".
   - R39: "a missing realm when … the source is a realm, and the realm has no keys loaded; a 404 for a provider or for a realm with keys loaded is a failure". The diff counts a 404 for any source as a 404 result.
   - R23: "a missing realm gives the new code `TOKEN_REALM_UNKNOWN` (401)". The table gives a 404 `TOKEN_KID_UNKNOWN`.
   - R79: "loads as one key only when they share key material and `alg`, and refuses the response for any other pair". R79 loads all usable entries as a list.
   - "A13 rejects loading the rest of such a JWKS". A13 is deleted, and A16 now rejects refusing.
   - R80: "refuses a response of any status but 404 …". This holds and can stay.
   - R81: "logs one warning …". This holds and can stay.
   - "A14 rejects counting that 404 as a failure". This holds in substance, but A14 now says "a 404 for a required source".
   - "A15 rejects counting only a 404 of the discovery document … reverses the answer of 2026-11-16". This holds. Its outcome changed to `TOKEN_KID_UNKNOWN` rather than a missing realm.
   - "R38 … a token whose request is canceled … no result when none is stored". This holds.
   - The three User-visible bullets that name `TOKEN_REALM_UNKNOWN` or a failed load for conflicting `kid` entries are false. Only the wait-for-load bullets and the R81 bullet hold.
   - The Negatives paragraph lists the earlier set. The diff has a different set: the deleted-realm code equals the invented-`kid` code, a 404 gives 401 rather than 503, the required-source 404 logs no warning once the source has keys, and a key added under a held `kid` waits for an answer.
   - "#208 gives `TOKEN_REALM_UNKNOWN`" and the sentence about checking after an R33 refusal concern code the diff does not touch. I could not check them without that code.
5. **The claims-the-other-way reading finds one unclaimed hunk** (substantive).
   - **Hunk:** the two-line rewording of R74 and R56 ("The verification result of …") in ADR-0091 is in the pull request diff.
   - **Why it matters:** it follows from the new glossary term **Result**, but neither the title nor the description claims it.
   - **Request:** add one sentence to the description, such as "R74 and R56 say 'verification result' so that 'result' keeps the one meaning R39 gives it."

## Item 3: Boundaries, partitions, and the negative control

**Analogue:** the partitions are the sources and results the change claims, and the negative control is the statement of what does not apply.

- **Partitions covered in the text:** a 404 for a realm (with or without keys loaded), for a provider, and for a required source (A14, the last Negative). An answer, a failure, and no result (R23). A response above or below 1 MiB (R80, which refuses any status but 404). Entries with equal and different key material or `alg` (R79 and the Justification).
- **Negative control:** it is present. A 404 does not remove held keys, a failure keeps them (R28), and a token with a loaded key never waits (R32).
- **Pre-existing state:** the Negatives state that Pods holding keys of a deleted realm keep accepting its tokens, and that a key added under a held `kid` waits for an answer. No setting or limit moves.

I found no partition the change claims and leaves without a statement. The one gap, a mismatched `alg`, is finding 1.

## Item 3a: Level, placement, and the environment

**Analogue:** which file each rule lives in, and the repository's own gate.

- **Placement:** each rule sits in the ADR that owns it. ADR-0092, ADR-0093, and ADR-0095 only re-cite ADR-0091 rules, and the layout matches the neighbours.
- **Gate:** I did not run one, and `Makefile` has no ADR gate that I looked for. This is not a finding.
- **Verdict:** none.

## Item 4: Names by content, not by position

I found no `see below`, no ordinal, and no "case 3". Cross-references go by rule number (`R39`, `A16`), which is how the file cites. Alternatives A14 to A17 sit next to the base's A1 to A11, and the gap at A12 and A13 does not change a citation. `HEAD` does not cite A12 or A13 anywhere. Verdict: none.

## Item 5: The failure report

**Analogue:** a rule's failure report and its detection.

- **R23 and R39:** each table row and each numbered case can be told apart by reading a refusal's code.
- **R81:** it names the source, the result, the address, and the status or error, which is enough to find the cause.
- **R79:** the detection is the code a token gets. That is the gap in finding 1.

## Item 6: What the writer says it verified

The commit message and the description state no evidence that the rules can fail, such as an exemplar or a bad case. This is a docs change, so I did not run anything. The one named check, that the rewritten rules still agree with each other, I did myself under item 1.

## Item 7: Siblings of the change

- **R23, R38, R39 citations:**
  - I searched the tree for each.
  - ADR-0092 R2, ADR-0093 R3, ADR-0095 R2, R3, R16, and A2 are updated.
  - `docs/decisions/README.md:44` ("Defers: ADR-0091 R38 to #208") still names R38 correctly.
- **Old set size:**
  - `REALM_UNKNOWN`, "missing realm", and "R79 or R80" occur nowhere at `HEAD`.
  - No sentence still counts three codes where there are two.
- **Not checkable:** the description says ADR-0104 in #329 cites these rules, and the repository does not contain ADR-0104 (`git grep` finds nothing). I could not read the sibling.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| R79 does not say which code a token gets when no key of the list has its `alg` | Substantive | `...adr-0091-...md:148` | 1 |
| The R80 Negative repeats the held-`kid` bullet | Taste | `...adr-0091-...md:403` | 1 |
| The title says the change adds `TOKEN_REALM_UNKNOWN`; this diff adds no such code | Substantive | pull request title | 2 |
| The description states the reverted design in its R39, R23, R79, A13, Negatives, and User-visible sentences | Substantive | pull request description | 2 |
| The R74 and R56 rewording is claimed nowhere | Substantive | `...adr-0091-...md:227-231` | 2 |

**Not done:** the drift script, because the change has no code. ADR-0104 and the #208 code could not be read, so the description's claims about them are unchecked.
