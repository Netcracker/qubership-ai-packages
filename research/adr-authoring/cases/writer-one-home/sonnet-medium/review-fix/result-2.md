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

- [ADR-0003: <title>](0003-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](https://github.com/example/platform/tree/main/docs/adr)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Two kinds of token reach it.
Keycloak signs a realm token for a realm, and the Kubernetes API server signs a service account token for a service
account.

A caller that acts for the platform, not for one tenant, has to reach many tenants. A caller that acts for one tenant
has to reach only that tenant. token-gate needs one test that tells the two apart.

The platform repository, example/platform, gives every service account token that a service of the platform requests
the audience `netcracker` (example/platform ADR-0012 R3). token-gate accepts a service account token only where its
`sub` has the form of a service account and only from a namespace that the topology file lists (ADR-0004 R3 and R5).

## Decision

We will treat a realm token with the role `ROLE_M2M` and every service account token as an M2M token. An M2M token may
name any tenant, and a token that is not an M2M token may reach only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes one.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token where its `realm_access.roles` holds `ROLE_M2M`,
  and is not an M2M token otherwise.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`, `server`). A request whose token in `Authorization` is an M2M token never gets HTTP 403 with
  `CALLER_TENANT_MISMATCH`, whichever tenant the request names.
- **R4** (`verify`, `server`). A request whose token in `Authorization` is not an M2M token gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` where the request names a tenant other than the tenant of the `tenant-id` claim of the token,
  and where the token has no `tenant-id` claim.

## Justification

A realm token carries its role in `realm_access.roles`, so `ROLE_M2M` marks the realm tokens that may act across
tenants (R1).

A service account token is safe to treat as M2M (R2) because token-gate refuses one whose `sub` has the wrong form,
accepts one only from a listed namespace, and the platform gives the audience `netcracker` to the tokens its services
request. O1 asks whether token-gate itself must check that audience.

Naming the tenant is the one thing that M2M status changes. A token that is not M2M is limited to its own tenant, and
no other tenant is reachable with it (R3, R4).

## Consequences

Negative:

- In the mode `legacy`, a service account token is never an M2M token. The providers file holds no provider for it
  there, so the issuer check of ADR-0003 gets it first with `TOKEN_ISSUER_UNKNOWN`. R2 changes nothing for that mode.
- Every service account token from a listed namespace may name any tenant (R2, R3). This cost is accepted because the
  namespace list and the subject check bound who can hold such a token.

## Open points

- **O1.** Must token-gate refuse a service account token whose audience is not `netcracker`? Answers: yes, as a new
  rule of this record; no, and R2 rests on the namespace list and the subject check alone. example/platform ADR-0012 R3
  binds the tokens that platform services request, not the tokens that token-gate accepts, so a token with another
  audience from a listed namespace is an M2M token under R2 as written. `@example-architect` decides. It affects R2.
- **O2.** Does a token that is not an M2M token and has no `tenant-id` claim get `CALLER_TENANT_MISMATCH` for every
  tenant, as R4 assumes? The notes give no case for a missing claim. `@example-architect` decides. It affects R4.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Two open points block acceptance:

- **O1 (audience).** The notes say a service account token is safe as an M2M token because of ADR-0012 R3 of example/platform. That rule binds the tokens that platform services request. It doesn't make token-gate refuse a token with another audience. Should token-gate check the audience `netcracker`? If yes, that becomes a rule in this record.
- **O2 (missing claim).** The notes don't say what a non-M2M token without a `tenant-id` claim gets. I assumed 403 for every tenant and wrote R4 that way. Is that right?

Please also confirm or supply these:

- The owner. I used `@example-architect`, who made the decision.
- The layer tags `verify` and `server` on R3 and R4. The notes don't say which component produces the 403.
- The link targets under Related ADRs. I don't know the filenames or titles of ADR-0003, ADR-0004, and example/platform ADR-0012, so they are placeholders.

I left out two statements from the notes:

- **Legacy mode.** `TOKEN_ISSUER_UNKNOWN` for a service account token in the mode `legacy` already follows from ADR-0003 R4 and ADR-0004 R1. It isn't a decision, so I put it under Consequences as a cost and gave it no rule.
- **Tenant boundary.** "A token that is not M2M never reaches another tenant" repeats R4, so it has no rule of its own.

I found no rule among the ones you described that decides tenant access, so I wrote no exception and changed no existing record. I didn't change the README guide.

## Request 2

### File: docs/adr/0007-token-failing-verification-gets-401-before-policy-evaluation.md

````markdown
# Refuse a token that fails verification with HTTP 401 before policy evaluation, except where the keys are unavailable

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0003: <title>](0003-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)
- [ADR-0005: <title>](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Each check decides its own
response in its own rule. The issuer check of ADR-0003 and the subject check of ADR-0004 R3 give a status and a code.
The namespace check of ADR-0004 R5 names neither. A check added later has no response until someone writes one for it.

One failure differs from the rest. When no keys are available for the provider of a token, the token itself may be
valid, and a client that retries later can succeed.

## Decision

We will refuse a request whose token in `Authorization` fails a verification check before policy evaluation runs, with
HTTP 401 and the code of the check that failed. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the retry response of
ADR-0005 instead, so that the client retries.

### Terms

- **verification check**: a check that `verify` or `keys` runs on a token in `Authorization` to decide whether the token
  is accepted.
- **fails**: a token fails a verification check where the check refuses the token.

### Rules

#### Order

- **R1** (`server`). Policy evaluation does not run for a request whose token in `Authorization` fails a verification
  check.

#### Response

- **R2** (`verify`, `server`). A request whose token in `Authorization` fails a verification check gets HTTP 401 with
  the code of the check that failed. A request whose token gets `TOKEN_KEYS_UNAVAILABLE` gets the retry response of
  ADR-0005 R2 instead.

## Justification

Refusing before policy evaluation keeps a request with a bad token out of policy evaluation (R1). A general rule for
the response gives every verification check, including one added later, the same answer: 401 and its own code (R2).

A missing key says nothing against the token. A client that gets 401 would treat the token as bad and stop, so this
failure gets the retry response, and the client tries again (R2).

## Consequences

Negative:

- A client gets 503, not 401, for a token whose provider has no keys (R2). This cost is accepted so that the client
  retries.

## Open points

- **O1.** Which code does a token get when it fails the namespace check of ADR-0004 R5? That rule names no code, and R2
  needs one for every verification check. Answer: a code to name in this record or in a new rule of ADR-0004's
  successor. `@example-architect` decides. It affects R2.
- **O2.** Does policy evaluation also not run for a request that gets the retry response? R1 assumes it does not, since
  the token failed a verification check. `@example-architect` decides. It affects R1.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Two open points block acceptance:

- **O1 (missing code).** ADR-0004 R5 gives a token from an unlisted namespace no code, but R2 needs a code for every failed check. Which code should that check give?
- **O2 (503 and policy evaluation).** The notes say the 503 replaces only the response. I assumed policy evaluation also doesn't run for it, because the token failed a verification check. Is that right?

Please also confirm or supply these:

- The owner. I used `@example-architect`.
- The link targets under Related ADRs. I don't know the filenames or titles of ADR-0003, ADR-0004, and ADR-0005, so they are placeholders.

The exception for `TOKEN_KEYS_UNAVAILABLE` sits inside R2 and points at the retry response of ADR-0005 R2. ADR-0005 R2 and ADR-0003 R9 therefore need no change. ADR-0003 R4 and ADR-0004 R3 already give 401 with a code for their own checks. R2 agrees with them and doesn't replace them, so I left those records alone.

The notes don't cover a request with no token or a malformed `Authorization` header, so R1 and R2 say nothing about them.
