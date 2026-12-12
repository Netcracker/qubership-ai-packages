# Final review: `08d388e..HEAD` (b6b79c5), reviewed against merge base `cd2f261`

**Inputs and limits**
- This is a change with no code, so §2a applies. It touches four ADR pages under `docs/decisions/`. The drift script printed nothing for the Markdown files, so it was not used. Every item below reads the §2a analogue.
- No separate task statement was given. The claimed cases come from the commit message of b6b79c5, which drops `TOKEN_REALM_UNKNOWN`.
- I did not load `change-description-authoring`, `english-developer-style`, or `apm-authoring`. The wording and slot findings below rest on the text of `final-review` alone.
- No previous report was given.
- The title and description were handed over as text and read over `cd2f261..HEAD`. I could not check claims about #208, #329, or the 2026-11-23 architect approval, because there is no network.

## Item 1: comments consistent with the code and with each other

Seven findings.

1. **Substantive: the pull request title and description describe the previous design.** The title says "add TOKEN_REALM_UNKNOWN". The text of the description is checked against the diff:
   - **Terms.** "Result (an answer, a missing realm, or a failure)" is false. `ADR-0091:69` defines a Result as "an answer, a 404, or a failure".
   - **Rules.**
     - The R39 bullet is false in three ways. It has no "missing realm" result. It calls "a 404 for a provider or for a realm with keys loaded" a failure, but R39 item 2 makes it a 404. It says "an answer for a JWKS that neither R79 nor R80 refuses", but R79 no longer refuses.
     - The R23 table has no `TOKEN_REALM_UNKNOWN` row. A 404 maps to `TOKEN_KID_UNKNOWN` (`:144`).
     - The R79 bullet is false. R79 loads all usable entries under one `kid` as a list, and A16 rejects refusing such a JWKS.
     - The A13 bullet is false. A13 does not exist in the file.
     - The sentence "a 404 for a realm in `keycloak.requiredRealms` counts like a 404 for any other realm with no keys loaded" is false. A 404 now counts the same for every source.
     - "ADR-0095 R16 lists the three codes under ADR-0091 R23" is false. The table gains only `R23` on the `TOKEN_KEYS_UNAVAILABLE` row.
   - **Opening paragraph.** "Answers the first question with a reason code of its own" is false. A17 rejects such a code.
   - **User-visible bullets.**
     - Bullet 1 (`TOKEN_REALM_UNKNOWN` instead of `TOKEN_KID_UNKNOWN`) is false. A deleted realm's token gets `TOKEN_KID_UNKNOWN`.
     - Bullet 4 (two usable entries under one `kid` fail the load) is false. Both entries load.
   - **Negative consequences.** The sentence naming a 404 from a proxy with no route is stale. A 404 from a proxy now gives 401 for every source, not only for a realm with no keys.
   - **Scope.** "Alternative A12 is not used" is incomplete, because A13 is also absent.
   - **If declined:** the pull request merges under a description of a design the diff removes. The reviewers, and ADR-0104 in #329, then cite a code and a refusal rule that the records do not contain.
   - **Request:** rewrite the title and description from b6b79c5. The title could read "define which results of a key load R23 gives which code". The description needs these corrections:
     - the result is "a 404", not "a missing realm";
     - there is no new code;
     - R79 loads a list of keys;
     - A14, A15, A16, and A17 are the alternatives;
     - ADR-0095 R16 gains only the R23 citation.
     - The #208 sentence about `TOKEN_REALM_UNKNOWN` must also go, or be checked against #208's current head.
2. **Substantive: `ADR-0091:178` says R38 has "two exceptions", but the text states three.** The three are the token that started or joined a load, the token whose wait runs out or whose request is canceled, and the token whose load R33 refused. A reader cannot tell which two count, and the sentence "is checked at that moment" does not say which results are then in scope. If declined, a reader can take "checked at that moment" as the last result of any age, which contradicts the wait rule. Request: state "three cases", or fold the cancel and timeout case into the first as a sentence of its own. Say that the result counted at that moment is one stored after the load started.
3. **Substantive: "Result" and "result" are used for two things.** `:69` defines **Result** as what a load stores. `:28` ("the M2M test whose result the verification returns"), `:224`, `:252` (R62, "the result of the verification"), and ADR-0092 R10 and R104 still say "result" for the verification's output. The change renamed only R74 and R56, to "verification result". If declined, "result of the verification" in R62 reads as a load result next to R38. Request: rename R62 to "verification result" too, or move the rename into one stated place.
4. **Taste: R36 (`:175`) and R20 (`:131`) still say "a reload that fails".** A 404 is no longer a failure but also keeps the keys. R28's second sentence covers it. "A reload that fails or ends in a 404" would remove the doubt.
5. **Taste: the first Negative consequence (`:377-380`) is one long sentence with four "whether/on which" clauses.** Splitting it into one clause per cause makes it readable once.
6. **Taste: the ADR numbering skips A12 and A13.** The base ends at A11 and the change adds A14 to A17. `ADR-0091:349` gives no reason for the gap. A one-line note would help a reader searching for A12 or A13.
7. **Terms the change introduces:** "Result" and "Last result" are defined once, in the glossary, before use. "Answer" has R39 for its definition. Other words are ordinary. No coinage.

## Item 2: claimed cases covered

This is a docs change, so the test of a rule is that a reader can tell whether a text obeys it.

| Claimed case (commit message) | Section |
| --- | --- |
| A 404 for any source keeps the keys and gives `TOKEN_KID_UNKNOWN` | R23 table, R39, R28, A14, A17 |
| `TOKEN_REALM_UNKNOWN` dropped from R23 and ADR-0095 R16 | Table of ADR-0095 R16 has none |
| The Justification of ADR-0095 says a 404 is not an outage | Added paragraph at `ADR-0095:119` |
| A15 still stands | `ADR-0091:354` |
| R79 loads all usable entries under one `kid` and verifies by any key; entries with an `alg` check only that `alg`; A16; A13 gone | R79, A16 |
| R80 stays | R80 |
| Four new Negatives | A deleted realm gets the `kid` code (`:388`), a 404 for a provider or a realm with keys gives 401 (`:381`), no warning for a late 404 of a required source (`:394`), a key added under a held `kid` (`:400`) |

All of these are covered. The Negatives also list the R80 refusal consequence, which is not a case the commit message claims.

Commands to run: none.

**Hunks the pull request text does not claim.** The description was handed over and is read the other way.
- **Substantive: the R74 and R56 rename ("verification result").** The commit message and the description do not mention it. If declined, a reader finds an unexplained edit to two rules. Request: add one sentence saying the rename keeps "Result" for the term of `:69`, or move the rename out.
- **Substantive: the Negative about a key added under a held `kid` (`:400`).** This cost exists only because R79 loads a list. The description does not name it, and its Negatives are the old four. Request: claim it in the Negatives sentence.

## Item 3: boundaries, partitions, and the negative control

**Analogue:** the partitions are the sources (realm with and without keys loaded, required and not required, provider) and the outcomes (answer, 404, failure, no result).
- **Substantive: R79 with "whatever their number" is bounded only by R80's 1 MiB.** Each token that names that `kid` tries every key in the list.
  - A 1 MiB JWKS can list thousands of small EC entries under one `kid`.
  - One token then costs thousands of signature checks, against the 5 ms budget per request.
  - The change names no cap on the list, and the Justification at `:309` calls the 1 MiB limit enough.
  - Request: state a cap on entries per `kid` (and what a load does when it is exceeded) or the arithmetic that fits 5 ms.
  - If declined, a source that lists many entries under one `kid` pushes every request that names it past its budget.
- **Partitions the change covers:** the sources, with a negative control for each outcome in A14 to A17. The source that is not required and its R81 warning is in the table. A required source whose 404 starts after it has keys is in the Negatives.
- **Pre-existing state:** a Pod that holds keys before a 404 is covered at `:392`.
- **Mechanism replaced and other limits:** the limits R31, R33, R35, and R71 were not changed and still bound the loads.

## Item 3a: level, placement, and the environment

The rules live in the ADR that owns them. ADR-0092, ADR-0093, and ADR-0095 are touched only for citations. The README rule on `Defers: ADR-0091 R38 to #208` still names R38, which still exists. No gate command was run. None was named in the change.

## Item 4: names by content, not by position

None. The new rules cite rule numbers, and alternatives name their content in their titles. The A14 to A17 numbers are ordinals, but they are the records' own scheme.

## Item 5: the failure report

None. There are no assertions. A reader can tell whether a text obeys R39 from its three listed results, and R23's table has one row per result.

## Item 6: what the writer says it verified

Neither the commit message nor the pull request description states a verification. There is no trial of any rule against an exemplar or a bad case. For a docs-only change that is acceptable, but the writer has not said it.

## Item 7: siblings of the change

I searched for the old behavior and the cited rules in `docs/` with `git grep`.
- ADR-0092 R2, ADR-0093 R3, and ADR-0095 (R16 table, A2) cite R23 and are updated.
- ADR-0095 R2, R3, and the A3 text do not name R38 for the code of a missing realm.
- No other text states the old rule that a 404 for a realm with no keys is an answer.
- The set of codes grows by none, so no list of codes is out of date.
- `README.md:44` cites R38 as a deferred rule. R38 still exists, so it holds.

## Item 8: cases added at one site

None. This change has no history of added cases at one member. In the commits of `cd2f261..HEAD`, R39 is rewritten as a closed three-way list of results, so R39 is a case analysis over a closed set. Count: 1 rule collected, stopped at step 1.

## Added instructions

Not applicable. The change adds no skill or instruction file.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Pull request title and description describe the dropped design (`TOKEN_REALM_UNKNOWN`, missing realm, R79 refusal, A13, ADR-0095 R16) | Substantive | PR title and description; `ADR-0091:144,148,183` | 1 |
| R38 says "two exceptions" and states three; "checked at that moment" does not say which results count | Substantive | `ADR-0091:178-182` | 1 |
| "Result" collides with other uses of "result" (R62 and others); rename incomplete | Substantive | `ADR-0091:28,224,252` | 1 |
| R74 and R56 rename is claimed nowhere | Substantive | `ADR-0091:230,234` | 2 |
| The Negative on a key added under a held `kid` is claimed nowhere | Substantive | `ADR-0091:400` | 2 |
| R79 "whatever their number" has no cap below the 1 MiB of R80 against the 5 ms budget | Substantive | `ADR-0091:148` | 3 |
| R36 and R20 still say "a reload that fails" | Taste | `ADR-0091:131,175` | 1 |
| First Negative is one sentence with four clauses | Taste | `ADR-0091:377-380` | 1 |
| A12 and A13 are skipped in the numbering | Taste | `ADR-0091:349` | 1 |
