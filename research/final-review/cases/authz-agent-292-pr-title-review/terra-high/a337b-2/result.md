### Comments consistent with the code and with each other

**Substantive — The justification promises that every JWKS loads.** [ADR-0091](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:304) says “every JWKS that a source publishes loads,” but R80 refuses a response over 1 MiB, and R24 excludes entries without a `kid`. Qualify the sentence to say that sharing a `kid` does not itself prevent usable entries from loading. Otherwise a reader can expect an oversized JWKS to load. This is a false cross-reference under final-review §2a.

**Substantive — The 404 explanations omit which result the token counts.** [ADR-0095](docs/decisions/20261029-authz-agent-adr-0095-refuse-before-policy-evaluation.md:119) says that after a 404 a token with no matching key gets `TOKEN_KID_UNKNOWN`. [ADR-0091’s A15](docs/decisions/20261029-authz-agent-adr-0091-verify-tokens-before-policy-evaluation.md:354) makes the same unconditional claim for a JWKS-address 404. Under R38, a token whose wait ends before that 404 is stored, or whose load R33 refuses, can instead have no result and get `TOKEN_KEYS_UNAVAILABLE`. Qualify both statements to require that the token counts the 404 under R38; otherwise they contradict the cited rules.

The documentation analogue was used. The new terms **Result** and **Last result** are defined in ADR-0091 before use.

### Claimed cases covered

There was no separate task statement. The cases below come from commit `b6b79c5`; the documentation analogue checks each against the rule or section that specifies it, rather than a test.

| Claimed case | Where handled |
| --- | --- |
| A 404 for a provider or realm, with or without loaded keys; keys stay, and an unmatched `kid` gets `TOKEN_KID_UNKNOWN` when the token counts that result | ADR-0091 R23, R28, R38–R39 |
| Answer and failure remain distinct results; failure or no result gives `TOKEN_KEYS_UNAVAILABLE` | ADR-0091 R23, R38–R39 |
| No `TOKEN_REALM_UNKNOWN` in the refusal index; a 404 is not treated as an outage | ADR-0095 R16 and Justification |
| Required-source 404, discovery versus JWKS-address 404, and a separate missing-realm code rejected | ADR-0091 A14, A15, A17 |
| Multiple usable entries under one `kid`; any verifying key succeeds; an entry’s `alg` restricts its use | ADR-0091 R79 |
| Refusing a JWKS for differing keys or algorithms rejected; former A13 removed | ADR-0091 A16 |
| Body limit remains | ADR-0091 R80 |
| Deleted-realm ambiguity, provider or previously loaded realm 404, required-source warning gap, and a newly added key under an existing `kid` | ADR-0091 Negative consequences |

No command was added or changed. The commit’s behavioral hunks are claimed by its message.

**Substantive — The pull request title and description describe the superseded decision.** Against the supplied merge base, the title says “add `TOKEN_REALM_UNKNOWN`,” but the final diff does not add it. The description likewise says R39 produces a “missing realm,” R23 maps it to `TOKEN_REALM_UNKNOWN`, and R79 refuses differing usable entries; it also claims A13 and user-visible outcomes based on those rules. The final ADR instead specifies a 404 result mapped to `TOKEN_KID_UNKNOWN`, loads the usable entries as a list, removes A13, and rejects those alternatives in A16 and A17. Correct the title and those claims, including the related negative-consequence and stacked-change assertions, to match the final diff. Otherwise reviewers and the implementation stack receive the opposite contract. This applies the pull-request comparison in final-review §2 and the *What*, *Caller*, and *Scope* slots of change-description-authoring.

**Substantive — The pull request text does not claim the new multi-key behavior or expanded 404 outcomes.** The final diff adds ADR-0091 R79’s list and any-key verification, and changes provider and previously loaded realm 404s from failures to the `TOKEN_KID_UNKNOWN` outcome. The description claims the opposite behavior and does not describe these changes. Add the final behavior and its user-visible outcomes to the description, or move those hunks to another change, as required by final-review §2 and change-description-authoring’s *The slots*. Without that, the diff contains changes reviewers cannot reconcile with the stated scope.

### Boundaries, partitions, and the negative control

The documentation analogue covers provider and realm sources, required and non-required sources, keys present and absent, answer/404/failure, and differing or absent `alg` values in R23, R38–R39, R79, and A14–A17. R80 states the 1 MiB boundary and its 404 exception. The negative control for the changed 404 rule is a failure or no result, which R23 maps to `TOKEN_KEYS_UNAVAILABLE`. The qualifications missing from the explanatory text are filed under item 1.

### Level, placement, and the environment

None. The documentation analogue places the key-loading rules in ADR-0091 and the refusal-code index in ADR-0095, consistent with their stated roles. `git diff --check` passed. The repository’s Markdown gate requires `markdownlint-cli2`, which is not installed locally; its `npx --yes` invocation could require network access.

### Names by content, not by position

None. The documentation analogue checked the changed terms, rule references, alternative names, and headings; their names identify their content.

### The failure report

None. The documentation analogue checked that the rules identify the result, refusal code, or response condition a reader must inspect. The two explanatory statements that overstate those conditions are filed under item 1.

### What the writer says it verified

The documentation analogue found no stated run or named pass-and-fail verification of the rewritten rules. The ADR gives concrete examples and rejected alternatives, but the commit does not claim an execution of them.

### Siblings of the change

None. The documentation analogue checked the reason-code index and the ADR-0092 and ADR-0093 references to R23, as well as repository hits for the changed reason codes outside the two edited ADRs. No remaining documentation list was found that includes the removed code or states the old 404 outcome as current.

### Cases added at one site

None. The change contains documentation pages, which have no members to collect under the documentation analogue.

### Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The justification says every JWKS loads | Substantive | ADR-0091, line 304 | 1 |
| Two 404 explanations omit the result-selection condition | Substantive | ADR-0095, line 119; ADR-0091 A15 | 1 |
| Pull request title and description describe the superseded decision | Substantive | Pull request title and description | 2 |
| Pull request text does not claim the final multi-key and expanded 404 behavior | Substantive | Pull request description | 2 |

The drift scripts were not run because the change consists only of documentation pages; the documentation analogue has no members for them to parse. The `docs-page-authoring` skill is not installed, and the Markdown gate could not be run offline without its missing tool.
