# Final review of `08d388e..HEAD` (PR diff `cd2f261..HEAD`)

**Inputs.** Nothing here is a task statement, so the claimed cases come from the commit message (`b6b79c5`) and from the PR description. The merge base is `cd2f261`, and the PR diff is four ADR files (0091, 0092, 0093, 0095). The commit under review (`08d388e..HEAD`) is the single commit `b6b79c5`. The skills used were `english-developer-style` and `apm-authoring`, plus `final-review` itself. I used the "change with no code" analogues (§2a) throughout.

**Drift script.** Not run: there is no code, only Markdown ADRs, so there are no members to parse.

**Previous report.** None.

## Item 1: comments consistent with the code and with each other

Analogue used: every statement one file makes about itself or another file (rule references, counts, table rows, glossary terms). I read each against the file it cites.

**F1 (substantive): the PR title and description describe a design the diff does not contain.** They are the reverse of what `b6b79c5` does.

Sentences of the description that are false against `cd2f261..HEAD`:
- Title: "add `TOKEN_REALM_UNKNOWN`". The code appears nowhere in the tree (`git grep` finds none), and A17 (`...adr-0091...md:363`) rejects such a code. Only the first half of the title holds.
- "**Result** (an answer, a missing realm, or a failure)". The glossary (`:69`) says "an answer, a 404, or a failure".
- R39 "a missing realm when … the source is a realm, and the realm has no keys loaded". R39 (`:182`) has "a 404, when a request of the load got a 404", for any source and with or without keys.
- R23 "maps … a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)". The R23 table (`:141`) gives a 404 `TOKEN_KID_UNKNOWN`.
- R79 "loads usable entries under one `kid` as one key only when they share key material and `alg`, and refuses the response for any other pair", and "A13 rejects loading the rest of such a JWKS". R79 (`:186`) loads all usable entries as a list. A16 (`:360`) rejects the refusal. There is no A13.
- "A 404 for a realm in `requiredRealms` counts like a 404 for any other realm with no keys loaded". Under the diff, a 404 for any source counts the same, with or without keys, so the realm qualifier no longer holds.
- "ADR-0095 R16 lists the three codes under ADR-0091 R23". The diff adds R23 to one row only (`TOKEN_KEYS_UNAVAILABLE`). The `TOKEN_KID_UNKNOWN` row is untouched, and no third code exists.
- The first User-visible bullet says `TOKEN_REALM_UNKNOWN`, and the fourth says a JWKS with conflicting entries fails the load. Both are false.
- Negative consequences: "a 404 from a proxy with no route gives the tokens of a realm with no keys 401 rather than 503" is true, but it holds for any source with or without keys, not only a realm with no keys. "Where nothing routes traffic by `/ready`, so do the tokens of a required realm that never loaded a key" has no sentence behind it in the diff.
- "#208 gives `TOKEN_REALM_UNKNOWN` for a missing realm". It cannot be verified from this tree, and it contradicts the diff's design.
- "the architect approved on 2026-11-23" contradicts the commit message, which says 2026-11-25.

Request: rewrite the title and description to what the diff does. For example, the title could be "docs(adr): define the results of a key load in ADR-0091 R23, R38, R39, and keep every key under one `kid`". The description needs the paragraph on the 404 for any source, the R79 list, A14 to A17, and the four Negatives of the commit message. The sentences above that this diff leaves false should be deleted.

**F2 (substantive): the new glossary term "Result" collides with "result of the verification", and the rename is partial.** The diff renames R74 and R56 to "verification result" (`:230`, `:234`). It leaves two other uses of "result" for something else:
- R62 (`:252`) still says "The cache holds the result of the verification".
- The glossary entry for the M2M test and the header link at `:28` still say "the result of the M2M test", and `:224` says "the result of the M2M test of ADR-0092 R6 to R8".

Within R38, "the result of a token under R23" (`:178`) is a third sense, where the result belongs to a token and is not stored by a load. Request: use "verification result" in R62, and say "the last result of its source" in R38 where the sentence means the stored one. Alternatively rename the load term, but then do it for every use.

**F3 (taste): dense sentences.** The first Negative (`:377-380`) is one sentence of about 60 words with three "whether" clauses. The shape is "A new fact spliced into a sentence that already worked" (`english-developer-style` §4). The preferred form is one sentence per cause.

**F4 (taste): numbering gap.** A11 is followed by A14. Anyone searching for A12 or A13 finds nothing, and this PR's description says "A12 is not used", so the gap looks intended. A one-line note in the record, or renumbering, would spare the reader the search.

**F5 (substantive, wording): "decides" has a component as subject.** `:288`, "A result stored during the wait decides as any last result does", gives a stored value a verb that names no mechanism (`english-developer-style` §5, personified components). Request: "R23 gives it the code of a last result".

**Terms the change introduces.** Result, Last result, and "stored" are defined once in the glossary (`:69-71`), before use, so they have a source. "Joined" comes from R30. "Required source" is defined (`:65`). No other coinage, apart from the collision in F2.

**Cross-file consistency.** ADR-0092 R2, ADR-0093 R3, and ADR-0095 R16, the link text, and A2 now cite R23 and say the same as R23 and R38. ADR-0095 A2 says "gives that code only after an answer or a 404", which matches the R23 table. I found no other file that cites R38 or R39 (`git grep`). The `README.md:44` example `Defers: ADR-0091 R38 to #208` is only an example.

## Item 2: claimed cases covered

Analogue used: each claimed case against the section that handles it. A rule's detection is the way a reader can tell a text obeys it.

| Claim (commit message) | Section |
| --- | --- |
| A load ends in an answer, a 404, or a failure | R39 `:178-188`, glossary `:69` |
| A 404 for any source keeps keys, and gives `TOKEN_KID_UNKNOWN` | R23 table, R28, R39, A14, A15, A17 |
| `TOKEN_REALM_UNKNOWN` dropped from R23 and the ADR-0095 table | R23 and ADR-0095 `:108` hold; the code appears nowhere |
| The ADR-0095 Justification says a 404 is no outage | ADR-0095 Justification and A2 |
| R79 list of keys, `alg`-bound entries | R79 `:186`, Justification `:306`, A16 |
| R80 stays | `:189` |
| Four added Negatives | `:376-407` all present |
| Result for a canceled or timed-out token | R38 `:181` (a token whose wait runs out, or whose request is canceled or reaches its deadline) |
| A token whose load R33 refused has no result | R38 `:182`, Justification `:286` |
| R81 warning for a source that is not required | R81 `:191`, with the exception for required sources in the Negatives |

No claimed case is missing. The pull-request reading is F1. For the other direction (hunks that no sentence of the description claims), the unclaimed hunks are:
- The R28 rewording.
- The R74 and R56 renames.
- The new Justification paragraphs.
- The ADR-0095 Justification rewrite.
- The two Negatives (the first and the key-added-under-a-held-`kid` one) that the description does not list.

These are all within what `b6b79c5` claims. They become findings against the description only through F1, and the rewrite in F1 should list them.

No command line is added or edited.

## Item 3: boundaries, partitions, and the negative control

Analogue used: the partitions are the sources, the results, and the sizes.

- **Source partitions.** The partitions are provider or realm, with or without keys loaded, required or not, and a 404 on discovery versus on `jwks_uri`. R39, A14, A15, and Negatives 2 to 5 cover them. The negative control is "a 404 is not an outage", with A14 for required sources.
- **R80 boundary.** It is stated exactly: longer than 1048576 bytes counts, and a 404 body is not read.
- **R79 partitions.** The cases are an entry with `alg`, an entry without, and entries of different `kty`. The Negative `:403` covers a key added under a held `kid`.
- **Pre-existing state.** Keys already loaded are the state the change meets. R28 and Negative `:392` cover it, including a deleted realm.

**F6 (substantive): R79's list has no count bound beyond R80's byte limit, and the cost on the 5 ms budget is not stated.** R79 loads usable entries "whatever their number". The Justification (`:309`) says the 1 MiB limit bounds the list length. A usable EC entry is around 150 bytes, so a list under one `kid` can hold thousands of entries. A token whose `kid` has such a list is tried against each entry whose `alg` fits. A bulk request of 20 to 50 tokens multiplies that. Even 1000 verifications is far past 5 ms. The count is controlled by a source, and the instructions require a bound on such a count at any size. Request: cap the usable entries per `kid`, and say what happens at the cap (refuse the response under R80's rule, or keep the first N). Otherwise record the worst-case verification count in the Consequences.

**Added instructions.** Not applicable: no skill or instruction file changed.

## Item 3a: level, placement, and the environment

- **Placement.** The rules sit in the ADR that owns them (0091), with citations updated in 0092, 0093, and 0095. Layout matches the sibling records, and the registration entries are unchanged.
- **Gate.** The docs have no offline gate in this tree.

None.

## Item 4: names by content, not by position

None. The new headings and cross-references use rule numbers and content. A14 to A17 are labels of the record's own scheme. F4 is the gap in them.

## Item 5: the failure report

None. The analogue is "every rule with a detection is reached by the artifact's own checklist". The README's `Check a change` walk reaches every rule. No new rule lacks a stated observable: R39 and R80 name the response, R81 names the log fields, and the R23 table names the code.

## Item 6: what the writer says it verified

Neither the commit message nor the PR description says what was checked: no exemplar that passes, no bad case that fails, no read-through for stale citations. The mutation gate does not apply because no Go code changed. As a consistency check, I grepped for `REALM_UNKNOWN` and `R38`, `R39`, `R23` across the repository, with the results given in Item 1.

## Item 7: siblings of the change

- **R23, R38, and R39 citers.** The sites are ADR-0092 R2, ADR-0093 R3, ADR-0095 (link text, R16 row, Justification, A2), and ADR-0091 itself. All updated.
- **Other rules that name "result".** R62, the M2M glossary entry, and `:28` (F2).
- **Rules that still say "a 404 is a failed reload".** `git grep` finds none. R36 and R28 are updated.
- **Rules that count a set.** The Negatives list is counted in the commit message as "four costs", and the diff adds six bullets, two of which the commit does not list as new (the first, and the R80 one). "Four" in the commit message is therefore short by two, which matters only if the description repeats it (F1).

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| PR title and description describe the dropped `TOKEN_REALM_UNKNOWN` design, the refusing R79, A13, and a three-code ADR-0095 R16 | Substantive | PR text (against `...adr-0091...md:141,182,186,360,363` and `...adr-0095...md:108`) | 1, 2 |
| "Result" collides with "result of the verification" and the M2M test result; the rename is partial | Substantive | `...adr-0091...md:28,178,224,252` | 1 |
| "A result stored during the wait decides…" gives a value a verb that names no mechanism | Substantive | `...adr-0091...md:288` | 1 |
| R79 list has no count bound beyond 1 MiB, and the cost on the 5 ms budget is unstated | Substantive | `...adr-0091...md:186,309` | 3 |
| First Negative is one 60-word sentence with three "whether" clauses | Taste | `...adr-0091...md:377` | 1 |
| A12 and A13 are absent between A11 and A14 | Taste | `...adr-0091...md:349` | 1 |
