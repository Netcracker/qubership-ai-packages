## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat realm tokens with ROLE_M2M and all service account tokens as M2M tokens, and let only M2M tokens name any tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R4.

### Related ADRs

- [ADR-0004: <title>](<link>)
- [example/platform ADR-0012: <title>](<link>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. A caller sends either a realm
token or a service account token. Each token that is not issued for a machine caller is tied to one tenant by its
`tenant-id` claim. The architecture meeting decided which tokens are M2M tokens and what that changes for the tenant a
request may name.

## Decision

We will treat a realm token that holds the role `ROLE_M2M` and every service account token as an M2M token, and we will
let only an M2M token name a tenant other than the one in its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes one. No other token is an M2M token.
- **verified token**: a token in `Authorization` that no rule of `verify` other than R3 refuses.
- **requested tenant**: the tenant that a request names in `<source of the tenant in a request>` (O1).

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token where its `realm_access.roles` holds `ROLE_M2M`.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant of a request

- **R3** (`verify`). A request whose verified token is not an M2M token gets HTTP 403 with `CALLER_TENANT_MISMATCH`
  where its requested tenant differs from the value of the `tenant-id` claim of that token, or where that token has no
  `tenant-id` claim (O3).
- **R4** (`verify`). A request whose verified token is an M2M token never gets `CALLER_TENANT_MISMATCH`, whatever its
  requested tenant is.

### Justification

A service account token is an M2M token (R2) because two checks limit who can present one. The subject check of
ADR-0004 R3 refuses a token whose `sub` is not a service account. The namespace check of ADR-0004 R5 accepts a token
only from a namespace that the topology file lists. Services of the platform request service account tokens with the
audience `netcracker` (example/platform ADR-0012 R3, on the audience of requested tokens). None of the rules that the
notes cite makes token-gate check the audience (O2).

The notes give no reason for R1, R3, and R4 beyond the decision itself.

### Alternatives considered

- **A1.** The meeting notes record no rejected alternative.

## Consequences

Negative:

- A holder of a service account token from a listed namespace can name any tenant (R2, R4). The notes accept this
  because of the subject and namespace checks.
- A caller whose realm token lacks `ROLE_M2M` and who names another tenant gets 403 (R3). The caller needs the role to
  continue.

Follow-ups:

- Assign `ROLE_M2M` in Keycloak to the realm tokens of every caller that has to name more than one tenant.

## Open points

- **O1.** Where does a request name its tenant (a path segment, a header, a body field)? The architect decides. It
  affects R3, R4, and the term **requested tenant**.
- **O2.** Must `verify` refuse a service account token whose audience is not `netcracker`? The notes say that the
  platform gives every such token this audience, but example/platform ADR-0012 R3 covers only the tokens that platform
  services request. Answers: (a) add a rule of `verify` that refuses another audience; (b) accept the subject and
  namespace checks alone. The architect decides. It affects R2.
- **O3.** The assumption in R3 is that a token that is not an M2M token and has no `tenant-id` claim gets 403 for every
  tenant. The alternative is another result for that token. The architect decides. It affects R3.
````

### Message to the user

I wrote `docs/adr/0007-m2m-tokens-and-tenant-access.md` as `Proposed`. Open points O1 to O3 block acceptance. I changed no accepted record.

Questions:

1. **Owner:** I set `example-architect` as owner and sole approver because the notes name only them. Is that right?
2. **Links:** I don't have the file names of ADR-0004 or the URL of example/platform ADR-0012. Please fill in the `<title>` and `<link>` placeholders under **Related ADRs**.
3. **O1:** Where does a request name its tenant? The notes don't say, and R3 and R4 need it.
4. **O2, audience check:** The notes say that ADR-0012 R3 "gives every such token the audience `netcracker`". That rule covers only the tokens that platform services request. Nothing the notes cite makes token-gate check the audience. A token from a listed namespace with another audience would still be an M2M token and could name any tenant. Do you want a `verify` rule that refuses other audiences?
5. **O3, missing `tenant-id`:** I assumed that a non-M2M token with no `tenant-id` claim gets 403 for every tenant. Is that right?
6. **Upgrade behavior:** I don't know what the service does today when a non-M2M token names another tenant. If it answers differently, the record needs a sentence under **Negative** naming that case and its test.
7. **Reasons and alternatives:** The notes give no reason for R1, R3, and R4 and name no rejected design. The record says so. If you have them, I'll add them.

Other decisions:

- **Left out:** I left out the last bullet of the notes, that a service account token gets `TOKEN_ISSUER_UNKNOWN` in the mode `legacy`. ADR-0004 R1 (no provider of service account tokens in that mode) and ADR-0003 R4 already produce that result, so it decides nothing new. I also left out "a token that is not M2M never reaches another tenant", because R3 already covers it.
- **Layer:** I tagged R1 to R4 `verify` because the existing 401 rules sit there. I can't see the code, so please check the layer.
- **Confirmation:** I left out **Confirmation** because I know of no existing check.

## Request 2

### File: docs/adr/0007-401-for-tokens-that-fail-verification.md

````markdown
# Answer a token that fails verification with HTTP 401 and the code of the failed check, except for unavailable keys

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1.

### Related ADRs

- [ADR-0003: <title>](<link>)
- [ADR-0004: <title>](<link>)
- [ADR-0005: <title>](<link>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Accepted records give some of
these checks their own result, such as `TOKEN_ISSUER_UNKNOWN` for an unknown issuer. They give other checks no result,
such as the namespace check of ADR-0004 R5. The architecture meeting decided the answer for a token that fails any
check.

## Decision

We will answer a request whose token fails a verification check with HTTP 401 and the code of that check, before policy
evaluation. A token that gets `TOKEN_KEYS_UNAVAILABLE` is the exception: its request gets the response that is defined
for that case, so that the client retries.

### Terms

- **verification check**: one requirement of a rule tagged `verify` that a token in `Authorization` must meet. A token
  fails verification where it fails at least one verification check.

### Rules

#### Response to a token that fails verification

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification is answered without policy
  evaluation, with HTTP 401 and the code of the verification check that failed. A request whose token gets
  `TOKEN_KEYS_UNAVAILABLE` (ADR-0003 R9) is answered with the unavailable-keys response of ADR-0005 R2 instead (O1, O2).

### Justification

A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2, so that the client retries (R1). The
notes give no reason for the 401 with the code of the failed check beyond the decision itself.

### Alternatives considered

- **A1. Answer a token that gets `TOKEN_KEYS_UNAVAILABLE` with HTTP 401 like every other failed check.** The exception
  in R1 excludes it. The notes make the exception so that the client retries.

## Consequences

Negative:

- Until O2 is answered, a token that would fail two checks may get the retry response of ADR-0005 R2 while the keys of
  its provider are unavailable, and get 401 only after the keys arrive.

## Open points

- **O1.** Which code does a token get when it fails a verification check that has no code in an accepted record? The
  namespace check of ADR-0004 R5 is one. Answers: (a) a new code for each such check, written as a rule of the record
  that owns the check; (b) one shared code. The architect decides. It affects R1.
- **O2.** Which code does a token get when it fails more than one verification check? Answers: (a) the check that comes
  first in a fixed order that a rule states; (b) the implementer's choice. The architect decides. It affects R1.
````

### Message to the user

I wrote `docs/adr/0007-401-for-tokens-that-fail-verification.md` as `Proposed`. Open points O1 and O2 block acceptance. I changed no accepted record.

Questions:

1. **Owner:** I set `example-architect` as owner and approver because the notes name only them. Is that right?
2. **Links:** I don't have the file names of ADR-0003, ADR-0004, and ADR-0005. Please fill in the `<title>` and `<link>` placeholders.
3. **O1, check without a code:** "The code of the check that failed" assumes that every check has a code. ADR-0004 R5 (namespace) states no result for a token from an unlisted namespace. Which code should it get?
4. **O2, several failures:** Which code applies when a token fails several checks? This also decides whether a token with unavailable keys can hide a 401.
5. **Reasons:** The notes give no reason for the general 401 rule, so the record says so. If you have one, I'll add it.

Other decisions:

- **Precedence:** R1 would otherwise conflict with ADR-0005 R2 for a token that gets `TOKEN_KEYS_UNAVAILABLE`. R1 therefore carries the exception, so no accepted record needs an edit.
- **Overlap:** ADR-0003 R4 and ADR-0004 R3 already give 401 with a code for two checks. R1 matches them, so I left them alone and did not cite them.
- **Layer:** I tagged R1 `verify` and `server`. The 401 rules sit in `verify`, and the order before policy evaluation probably sits in `server`. I can't see the code, so please check the layers.
- **Omitted:** I left out **Confirmation** because I know of no existing check.
