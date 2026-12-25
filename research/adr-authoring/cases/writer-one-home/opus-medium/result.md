## Request 1

### File: docs/adr/0007-limit-tokens-that-are-not-m2m-to-their-own-tenant.md

````markdown
# Let M2M tokens name any tenant and limit every other token to its own tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: TBD](TBD)
- [example/platform ADR-0012: TBD](TBD)

## Context

The service checks the token of each request before policy evaluation. The token in `Authorization` is a realm token or
a service account token. Keycloak puts realm roles into the tokens it signs. The Kubernetes API server does not, so a
realm role cannot mark a service account token as an M2M token.

## Decision

We will treat every service account token, and every realm token with the role `ROLE_M2M`, as an M2M token. An M2M token
may name any tenant, and every other token may reach only its own tenant.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that is an M2M token under R1 or R2.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token when its claim `realm_access.roles` holds
  `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). Every service account token in `Authorization` is an M2M token.

#### Which tenants a token may reach

- **R3** (`server`). A request whose token in `Authorization` is an M2M token passes the tenant check for any tenant it
  names. A request whose token in `Authorization` is not an M2M token passes the tenant check only for the tenant in the
  `tenant-id` claim of that token, and gets HTTP 403 with `CALLER_TENANT_MISMATCH` for any other tenant.

### Justification

A service account token needs no further mark to be an M2M token (R2), because the service already restricts its subject
(ADR-0004 R3) and its namespace (ADR-0004 R5).

## Consequences

Negative:

- Listing a namespace in the topology file gives every service account in it access to all tenants (R2, R3). In return,
  service accounts need no separate list of M2M callers.

## Open points

- **O1.** Is a service account token still an M2M token when its audience differs from the one in
  example/platform ADR-0012 R3? That rule covers the tokens that services of the platform request, and does not make
  this service check the audience. The answers are to accept any audience, as R2 is written, or to add an audience check
  to this service. @example-architect decides. Affects R2.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. O1 blocks `Accepted`.

**Questions**

1. For @example-architect: should token-gate check the audience of a service account token? The notes count the audience `netcracker` as a safeguard, but example/platform ADR-0012 R3 covers only the tokens that platform services request. A workload in a listed namespace could request a token with another audience. None of the token-gate rules I was given refuses it, and ADR-0007 R2 would let it name any tenant. I therefore left the audience out of the Justification and raised it as ADR-0007 O1.
2. Where does a request name its tenant: a header, the path, or something else? The notes don't say. If no existing record defines it, ADR-0007 R3 should.
3. Is `server` the right layer for the tenant check in ADR-0007 R3? I chose it without seeing the code.

**Left out of the record**

- **`TOKEN_ISSUER_UNKNOWN` in the mode `legacy`:** this already follows from ADR-0004 R1 and ADR-0003 R4, so a new rule would only repeat them.
- **"A token that is not M2M never reaches another tenant":** ADR-0007 R3 already requires this.

**To fill in before the merge:** the titles and links under **Related ADRs** are `TBD`, because I don't have the file names of ADR-0004 and example/platform ADR-0012.

## Request 2

### File: docs/adr/0007-refuse-tokens-that-fail-verification-before-policy-evaluation.md

````markdown
# Refuse a token that fails verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: TBD](TBD)

## Context

A token can fail verification because of its own content, or because the service has no keys to verify it with. In the
second case, the same token can pass later, once the service has the keys.

## Decision

We will refuse a request whose token in `Authorization` fails verification before policy evaluation, with HTTP 401 and
the code of the check that failed. Where the service has no keys for the token's provider, the request gets a response
that makes the client retry instead.

### Terms

- **fails verification**: a check of the layer `verify` or `keys` refuses the token with an error code.

### Rules

#### Response to a token that fails verification

- **R1** (`server`, `verify`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of
  the check that failed, before policy evaluation. As an exception, which holds only while ADR-0005 R2 binds, a request
  whose token in `Authorization` gets `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead.

### Justification

The exception in R1 lets a client with a valid token recover by retrying. HTTP 401 would tell that client that its token
is at fault.
````

### Message to the user

I drafted ADR-0007 as `Proposed`, with one rule and no open points. Once the team signs off, it can move to `Accepted` with the acceptance date.

- **Exception:** ADR-0007 R1 points at ADR-0005 R2 for `TOKEN_KEYS_UNAVAILABLE` and does not copy its status or header. No accepted record needs a change.
- **Please confirm the scope:** I defined "fails verification" as a refusal by a check in the layer `verify` or `keys`. A request with no token in `Authorization` is outside ADR-0007 R1, because the notes cover only a token that fails. Should a missing token also get HTTP 401? If so, which code should it carry?
- **Please confirm the layers:** I tagged ADR-0007 R1 with `server` and `verify` without seeing the code.
- **To fill in before the merge:** the title and link of ADR-0005 under **Related ADRs** are `TBD`, because I don't have its file name.
