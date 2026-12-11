# Final review: `08d388e..HEAD`, one commit (`b6b79c5`, "drop TOKEN_REALM_UNKNOWN and keep every key under one kid")

**Inputs.**
- **Task statement:** none was handed over. I took the claimed cases from the commit message, as the caller said.
- **Pull request:** title and description were handed over as text. The merge base is `cd2f261`, and the PR diff is `cd2f261..HEAD` over 4 ADR files.
- **Previous report:** none, so there is no round-over-round table.
- **Skills loaded:** only `final-review`. The skills directory has `english-developer-style`, `apm-authoring`, `test-authoring`, `change-description-authoring` and `root-cause-fix`. I did not load them, so findings cite their rules only through the form's own wording. `docs-page-authoring` is not in the directory.
- **Analogue:** the change is docs only (ADR text), so §2a applies. I did not run `comment-drift.py`, because there is no code to parse.

## Item 1: Comments consistent with the code and with each other (analogue: every statement the change adds, edits or makes false, checked against the text it describes)

**F1. The PR description and title state the opposite of the diff (substantive).**
- **Where:** the PR title, "…and add TOKEN_REALM_UNKNOWN", and these sentences of the description:
  - "answers the first question with a reason code of its own";
  - "**Result** (an answer, a missing realm, or a failure)";
  - the R39 bullet ("a missing realm … a failure … a 404 for a provider or for a realm with keys loaded");
  - the R23 bullet ("a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)");
  - the R79 bullet ("refuses the response for any other pair");
  - "A13 rejects loading the rest of such a JWKS";
  - "A14 rejects counting that 404 as a failure" (the first half holds; A14 now covers every required source, not a realm);
  - "ADR-0095 R16 lists the three codes under ADR-0091 R23";
  - User-visible bullets 1 and 4 ("`TOKEN_REALM_UNKNOWN` instead of `TOKEN_KID_UNKNOWN`", "fails the load");
  - the Negative consequences "where nothing routes traffic by `/ready`, so do the tokens of a required realm", and "a key it added does not load" for R79 refusals.
- **What the diff does instead:**
  - R23's table has two codes, and a 404 gets `TOKEN_KID_UNKNOWN`.
  - R39 has no missing-realm case, and every 404 is a 404 result, whatever the source or the keys held.
  - R79 loads all usable entries under one `kid` as a list.
  - A13 is absent.
  - A16 rejects refusing such a JWKS.
  - A17 rejects a code of its own.
  - ADR-0095 R16 lists only `TOKEN_KID_UNKNOWN` and `TOKEN_KEYS_UNAVAILABLE`.
- **What still holds:** R38, R80 (1 MiB, 1048576 bytes, after gzip removal), R81, A15 and its reversal of 2026-11-16, the citations in ADR-0092 R2, ADR-0093 R3 and ADR-0095 A2, the canceled/deadline user-visible bullets, and the one-warning bullet.
- **Two claims the offline review cannot check:**
  - "#208 gives `TOKEN_REALM_UNKNOWN`".
  - "ADR-0104 in #329 cites these rules as this change leaves them". If ADR-0104 cites the removed code or the R79 refusal, it is stale too.
- **Request:** rewrite the title and description from the diff. For example, title it "define which responses ADR-0091 R39 counts as an answer, and keep every key under one kid". Delete the false sentences above and state the architect's decision of 2026-11-25 in their place. Say that #208 still gives `TOKEN_REALM_UNKNOWN`, so the code and the ADR now differ.
- **If declined:** reviewers and ADR-0104's author act on a code and a refusal rule that the ADR drops, and `Closes #289` closes the issue with a description that contradicts the record.

**F2. The reverse reading over the PR diff files hunks the description does not claim (substantive).** The description is stale throughout, so the rewrite in F1 must also claim these hunks, in the slots `change-description-authoring` gives them:
- ADR-0095 Justification: "A 404 does not count as such an outage".
- R79 as a list, with its Justification paragraph and the new Negative about a key added under a held `kid`.
- A16 and A17.
- The renames of R74 and R56 to "verification result".
- R28 "when a load ends in an answer".
- The change from `A12`/`A13` to the gap before `A14`.

**F3. A17 and the defined term "answer" (substantive wording, coined-term check).** `Result` defines "an answer" as a JWKS and keeps a 404 as a separate result. A17 (ADR-0091 line 363) says "a token whose source *answered* a load with a 404". A reader takes this as the result "answer". The same file uses "answered" in this way again at line 356, "A `jwks_uri` that answers 404 after its discovery document answered 200". There it means an HTTP reply, which is ordinary use. **Request:** change A17 to "a token whose last result is a 404". **If declined:** a reader of R23/R39 can take A17 as rejecting a code for the answer case.

**F4. R38 can be parsed two ways (substantive wording).** ADR-0091 lines 178-182 say "with two exceptions". The text then gives three statements: the joined-load exception, the "wait runs out, or request canceled … is checked at that moment" sentence, and the "R33 refused has no result" sentence. The reader must decide which two are the exceptions. It is also not said what "checked at that moment" counts. The description gives it as "counts only a result stored after that load started", but R38 does not say so. **Request:** unpack R38 into a short list. The first item is the default, which is the last result. The next items are, in turn, a token that started or joined a load, a token whose wait ends early, and a token whose load R33 refused. Each item says which result counts. **If declined:** implementers can read the cancel/deadline case two ways, and the 503/401 choice in that case is the one the issue asked about.

**F5. Taste.** R79 and the Negative consequences name `TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID` for a held list that none of its keys verifies. They do not say which, so R77 decides by the order of checks. Stating "R77 applies across the keys of a list" would end the question. Nothing false is left if this is declined.

**F6. Taste.** The "key added under a held `kid`" sentence appears in two Negative bullets, the new one and the last one (lines 400-402 and 403-408). One bullet can link to the other. Nothing false is left if this is declined.

**Terms the change coins.** The new terms are Result, Last result, the verbs "stores" and "stored", and the noun "list of keys". Each is defined in the glossary or has the field's word. "Usable" is the base's word (R14). The only issue is F3.

## Item 2: Claimed cases covered (analogue: the section that handles each claim)
Claims come from the commit message and the PR text. The PR title and description are read over `cd2f261..HEAD`, and the commit message over `08d388e..HEAD`.

| Claim | Section |
| --- | --- |
| A 404 for any source keeps keys and gives `TOKEN_KID_UNKNOWN` | R23, R28, R39 |
| ADR-0095 R16 and Justification say that a 404 is not an outage | ADR-0095 table, Justification |
| A14, A15, A17 | ADR-0091 lines 349-365 |
| R79 as a list, A16, A13 gone | line 148, line 360 |
| R80 stays | line 151 |
| Four new costs | Consequences bullets 3, 4 (plus the changed proxy-404 bullet), 5, 6, 7 |
| Warning for a source not required | R81 |

Every commit-message claim holds. The PR title and description fail as F1 and F2 state.

There is no command in the change for someone to run.

I found no hunk that changes a rule beyond the commit message, apart from F2.

## Item 3: Boundaries, partitions, and the negative control (analogue: the genres and modes the change claims, and the statement of what does not apply)

none. The partitions are:
- a 404 with keys loaded, a 404 with no keys, and a 404 for a provider and for a realm: R39 and the Justification;
- required and not required: A14, R81, and Consequences bullet 5;
- an entry with an `alg`, an entry without one, and a different `kty`: R79 and its Justification;
- 1 MiB: R80, stated as "longer than 1 MiB (1048576 bytes)", with a 404 body not read.

The negative control is the statement of what does not apply: the Alternatives and Negative consequences state it. No earlier state needs checking, because this is a record, not a migration. A source that returned a refused response with held keys is covered by the R80 Negative.

Added instructions: this is a decision record, not a skill, so the table does not apply.

## Item 3a: Level, placement, and the environment
none. All text sits in the ADRs that already hold these rules, and ADR-0092, ADR-0093 and ADR-0095 are changed only where they cite R23. I did not run the repository's gate; no gate runs offline here.

## Item 4: Names by content, not by position
none. The new cross-references name rules and alternatives (R23, A17). The gap between A11 and A14 is not a name by position; A12 and A13 are simply not used (taste, nothing to change).

## Item 5: The failure report
none. A rule's detection here is its text. Each rule states its outcome in a result and a code, so a violation names what to look at.

## Item 6: What the writer says it verified
The commit message gives no exemplar and no bad case for the rules (no tests, no run). Nothing in the change shows that the rewrite of R79, R23, R38 and R39 was checked against its worked cases. The Negative consequences carry the examples. I did not run anything to supply it.

## Item 7: Siblings of the change
- Searched `docs/`, `internal/` and `policies/` for `REALM_UNKNOWN`, `missing realm`, `R79`, `A13`, `R38`, `R39` and `KID_UNKNOWN`. No other file states the old behavior as current. ADR-0092, ADR-0093 and ADR-0095 cite R23 consistently.
- `docs/decisions/README.md:44` is an example line ("Defers: ADR-0091 R38 to #208") and still holds.
- `policies/` (Rego) is out of scope.
- The set that gained members is the reason codes: ADR-0095 R16's table lists the codes that ADR-0091 R23 gives, and it matches R23. No sentence counts the codes as three.
- Within ADR-0091 itself, R21, R32 and R36 still say "a key" and "a reload that fails". R28 covers the 404 case, so none is false.

## Item 8: Cases added at one site
- **Members:** a docs page has no members, so the entry is `none`. The rules R23, R38 and R39 each changed in 3 or more commits of the range. Step 1 shows no list of instances: each commit moved the rule's content (missing realm, then a 404), not one more case, so this is a design reversal and not a recurring class.
- **Count:** 3 rules, stopped at step 1.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F1. PR title and description state `TOKEN_REALM_UNKNOWN`, a missing-realm result, an R79 refusal and A13, and the diff does the opposite | Substantive | PR title and description (quoted above) | 1 |
| F2. Hunks of the PR diff the description does not claim: ADR-0095 Justification, R79 as a list, A16, A17, R74/R56 rename, R28 | Substantive | PR description; ADR-0091 lines 148, 230, 234, 360-365; ADR-0095 Justification | 2 |
| F3. A17 uses "answered" for a 404 while `Result` defines an answer as a JWKS | Substantive | ADR-0091 line 363 | 1 |
| F4. R38 says "two exceptions" and gives three statements | Substantive | ADR-0091 lines 178-182 | 1 |
| F5. R79 and the Negatives leave open which code a list that no key verifies gets | Taste | ADR-0091 line 148, lines 400-408 | 1 |
| F6. The held-`kid` sentence appears in two Negative bullets | Taste | ADR-0091 lines 400-408 | 1 |

Not done: I could not check the claims about #208, #329 and ADR-0104 (no network, and ADR-0104 is not in this repository), and I did not run `comment-drift.py`, because the change has no code.
