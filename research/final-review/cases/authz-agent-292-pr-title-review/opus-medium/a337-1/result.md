# Final review of b6b79c5: "docs(adr): drop TOKEN_REALM_UNKNOWN and keep every key under one kid"

The ADRs are consistent with this decision, but the pull request's title and description are not. They were written for the previous design, which added `TOKEN_REALM_UNKNOWN` and refused a JWKS with several entries under one `kid`, and they now contradict the diff.

**Inputs**
- No task statement was handed over. The claimed cases come from the commit message alone.
- The change is docs only: two ADRs. Every item below uses the analogues of §2a for a docs page.
- I ran `comment-drift.py` and `comment-drift.py --history cd2f261 HEAD`. Both printed nothing, because Markdown has no members to parse.
- The pull request's diff is `cd2f261..HEAD`, which also touches ADR-0092 and ADR-0093.
- Skills loaded: `english-developer-style` and `change-description-authoring`. `docs-page-authoring` is not installed, so the doc-comment checklist step has no owner here.

## Item 1: comments consistent with the code and with each other (analogue: statements in the ADRs)

**1a. Substantive: the result name "404" makes a sentence read as circular.**
- Where: ADR-0091 A14, line 350, *"Rejected by R39, under which a 404 for any source is a 404 rather than a failure"*.
- Problem: the result is named after the HTTP status, and R39 item 2 (line 186) reads *"a 404, when a request of the load got a 404"*. A reader parses A14 twice before seeing that one "404" is the status and the other is the result. The old term "missing realm" did not collide with the status.
- Request: unpack it, for example *"Rejected by R39, which ends a load that got a 404 in the result 404, not in a failure, for every source, so that R23 …"*. Alternatively, give the result a name that is not the status code, in the Terms and everywhere it is used.
- If declined: the rule that decides A14 reads as a tautology.

**1b. Substantive: a sentence states something false.**
- Where: ADR-0091 Justification, lines 305–306, *"so every JWKS that a source publishes loads, and the order of its entries decides nothing (R79)"*.
- Problem: R80 refuses a JWKS body over 1 MiB, so not every JWKS loads.
- Request: *"so a JWKS loads whatever keys it lists under one `kid`, and the order of its entries decides nothing (R79)"*.

**1c. Substantive: a fact spliced into a sentence that already worked (`english-developer-style` §4).**
- Where: ADR-0091 lines 288–289, *"A result stored during the wait decides as any last result does, because a 503 after an answer would report an outage that did not happen, and R23 gives a 404 the code of an answer (R23, R38, R39)."*
- Problem: the last clause is a new fact appended to a reason, and it reads as a second reason.
- Request: end the sentence after "did not happen (R23, R38)". Then add a separate sentence: *"After a 404, R23 gives the same code as after an answer (R39)."*

**1d. Taste: R23's table (lines 141–145) has two rows that give the same code.**
- A single row, "An answer or a 404 | `TOKEN_KID_UNKNOWN`", reads faster.

**1e. Taste: the R80 Negative now duplicates a new Negative.**
- The last sentences of the R80 bullet (lines 405–406, *"When the source added the key under a `kid` the agent already holds, … gets `TOKEN_ALG_NOT_ALLOWED` or `TOKEN_SIGNATURE_INVALID`"*) restate the new bullet at lines 400–402.
- That case is no longer specific to a refused response, so the R80 bullet could drop those sentences.

**Terms:** "Result", "Last result" and "404" are defined in the Terms of ADR-0091, so there are no coinages.

## Item 2: claimed cases covered (analogue: the section that handles each case)

| Claim in the commit message | Section that handles it |
| --- | --- |
| A load ends in an answer, a 404, or a failure | Terms "Result"; R39 |
| A 404 for any source keeps the keys the agent holds | R28 ("removed only when a load ends in an answer"); Justification lines 291–296 |
| A `kid` that matches no loaded key after a 404 gets `TOKEN_KID_UNKNOWN` | R23 table |
| R23 and the ADR-0095 R16 table drop `TOKEN_REALM_UNKNOWN` | R23; ADR-0095 table. `git grep REALM_UNKNOWN` finds no hit left |
| The ADR-0095 Justification says a 404 is not an outage | ADR-0095 lines 119–121 |
| A14, A15 and A17 | ADR-0091 lines 349–365 |
| R79 loads a list, any key may verify, and `alg` restricts a key | R79; Justification lines 304–309 |
| A16 is added, A13 is removed, R80 stays | lines 360–362; no A13 left; R80 unchanged |
| The four new Negatives | lines 387–402 |

There are no commands to run. Every hunk is claimed by the commit message.

**2a. Substantive: the pull request title and description describe the superseded design.**

The diff is `cd2f261..HEAD`. These parts of the text are false against it:

- **Title**, *"and add TOKEN_REALM_UNKNOWN"*: no part of the diff adds that code.
- *"answers the first question with a reason code of its own"*: A17 rejects a code of its own.
- *"a missing realm when a request of the load got a 404, the source is a realm, and the realm has no keys loaded; a failure in every other case, such as a 404 for a provider or for a realm with keys loaded"*: R39 now ends every load that got a 404 in the result 404, for any source.
- *"a missing realm the new code `TOKEN_REALM_UNKNOWN` (401)"*: R23 now gives a 404 `TOKEN_KID_UNKNOWN`.
- *"R79 loads usable entries under one `kid` as one key only when they share key material and `alg`, and refuses the response for any other pair … A13 rejects loading the rest of such a JWKS."*: R79 now loads them as a list, and A16 rejects the refusal. There is no A13.
- *"ADR-0095 R16 lists the three codes under ADR-0091 R23"*: that table now lists two codes.
- User-visible bullet 1 (*"refused with 401 and `TOKEN_REALM_UNKNOWN` instead of `TOKEN_KID_UNKNOWN`"*): such a token gets `TOKEN_KID_UNKNOWN`, as on `main`.
- User-visible bullet 4 (*"A JWKS that lists two usable entries under one `kid` … fails the load"*): it now loads every entry. The part about bodies over 1 MiB still holds.
- *"A 404 for a realm in `keycloak.requiredRealms` counts like a 404 for any other realm with no keys loaded, as on `main`"*: it now counts like a 404 for any source, with or without keys loaded.
- The Negatives paragraph names *"the tokens of a realm with no keys"*: the cost now reaches any source.
- *"#208 (e759672a) gives `TOKEN_REALM_UNKNOWN` for a missing realm"* sits beside *"The keys code of these rules is in the stack"*: the two now disagree, because these rules have no such code. I could not read #208.
- The problem paragraph (*"the audit and the metric of a refusal report a deleted tenant as a token with an invented `kid`"*) is still true of `main`, but this change no longer fixes it. It is now listed as a Negative (lines 387–389).

**Reading the other way**, these hunks in the diff are claimed by neither the title nor the description:

- A 404 for a provider, or for a realm with keys loaded, now gives `TOKEN_KID_UNKNOWN` (401) instead of the 503 that `main` gave (R39, R23).
- R79 now loads several keys under one `kid` and filters them by `alg`.
- A16 and A17 are added.
- Three Negatives are added: the code a deleted realm's tokens get, a key added under a `kid` the agent already holds, and the missing warning for a 404 at a required source once the agent is ready.
- The new sentence in the ADR-0095 Justification.

**Request:** rewrite the title, the rule list, *User-visible changes* and the Negatives paragraph from this diff (`change-description-authoring` §2, *Pull request title* and *Pull request description*). For example, the title could be *"docs(adr): define which responses ADR-0091 R39 counts as an answer, and give a 404 the code of an answer"*. The `ADR-0104 … (d1607e02)` claim also needs re-checking. I could not read that commit or #329.

**If declined:** reviewers and the squash commit record a reason code and a refusal rule that the ADR rejects.

## Item 3: boundaries, partitions, and the negative control

These partitions are addressed:
- source kind: provider (Justification lines 298–299, Negatives) and realm;
- keys loaded or not (R28, Negatives);
- required or not (A14; Negatives lines 393–398; R81);
- discovery 404 versus `jwks_uri` 404 (A15);
- `alg` present or absent on an entry (R79);
- the state left by earlier loads: keys held before a 404 stay (R28).

**3a. Taste: the work of one token now grows with the length of a list.**
- Where: R79 (*"whatever their number"*) and the Justification at lines 308–309 (*"The limit of 1 MiB … bounds … the length of a list"*).
- Problem: the only limit left on the list is R80's 1 MiB. That allows roughly 15,000 Ed25519 entries, or roughly 2,500 RSA entries, under one `kid`. A token with a forged signature would try every key that `alg` does not exclude, which is far over the 5 ms request budget.
- Why taste: the key source, not the caller or a PIP, controls the count, and normal JWKS sizes are far below this. Under AGENTS.md's scoping I do not file it as substantive.
- What it improves: a cap on keys per `kid` derived from the 5 ms budget would make the bound explicit.

## Item 3a: level, placement, and the environment

none. R79 sits under *Finding a key*, the new alternatives follow the numbered list, and the Negatives sit with their siblings. The repository's gate is `markdownlint-cli2`, which is not available offline. A manual check found no line longer than the configured 400 characters.

## Item 4: names by content, not by position

none. The new references are rule and alternative IDs (R79, A16, A17), and "the two" at line 294 refers to the pair named in the sentence before it.

## Item 5: the failure report

none. An ADR has no checklist, and each rule changed is concrete enough to check against code: R23's table, R39's three cases, and R79's `alg` restriction.

## Item 6: what the writer says it verified

The change carries no evidence beyond the commit message's attribution of the decision to the architect on 2026-11-25. No exemplar and no bad case are named. For an ADR, I note this and do not file it.

## Item 7: siblings of the change

I searched `HEAD` for the old behavior:
- `git grep` for `REALM_UNKNOWN`, `missing realm`, `A13`, `R79`, `R39`, `R23` and `KID_UNKNOWN` outside `policies/`: the only hit left is A17, which uses "missing realm" on purpose.
- ADR-0092 R2 and ADR-0093 R3 cite R23 only for `TOKEN_KEYS_UNAVAILABLE`, which still holds.
- The README and `authn.go` describe the current Rego-era loader, not these rules.
- ADR-0104 (#329) is outside the repository, and I could not read it. If it cites `TOKEN_REALM_UNKNOWN`, the R79 refusal or A13, it is stale. Item 2a covers this.

none, apart from that unchecked text.

## Item 8: cases added at one site

none. The change touches only docs pages, which have no members, and `--history` listed nothing.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| PR title and description describe the superseded design (`TOKEN_REALM_UNKNOWN`, the R79 refusal, A13, three codes) and leave the new 404 and list behavior unclaimed | Substantive | PR title and description | 2 |
| "a 404 for any source is a 404 rather than a failure": the result name collides with the HTTP status | Substantive | ADR-0091 line 350 (A14), line 186 | 1 |
| "every JWKS that a source publishes loads" is false under R80 | Substantive | ADR-0091 line 305 | 1 |
| Fact spliced into the reason sentence about results stored during the wait | Substantive | ADR-0091 lines 288–289 | 1 |
| Per-token cost grows with the list under one `kid`, bounded only by 1 MiB | Taste | ADR-0091 R79, lines 308–309 | 3 |
| R23 table has two rows with the same code | Taste | ADR-0091 lines 143–144 | 1 |
| R80 Negative repeats the new Negative about a key added under a held `kid` | Taste | ADR-0091 lines 405–406 | 1 |

Some checks could not be done:
- `markdownlint-cli2` is not installed offline, so the lint gate did not run.
- #208 and #329, and commits `e759672a` and `d1607e02`, are not in this repository and there is no network, so the description's claims about them are unverified.
