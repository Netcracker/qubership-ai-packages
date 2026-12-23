## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Allow cross-tenant requests only for M2M tokens

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/TBD)

## Context

Token-gate verifies tokens before policy evaluation. Keycloak and the Kubernetes API server
issue tokens to different kinds of callers.

The architect, @example-architect, decided how the service identifies M2M callers and
restricts tenant access.

## Decision

We will classify M2M tokens by their provider and claims. Only requests with M2M tokens
may pass the tenant check for tenants other than their own.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that meets the classification in R1.
- **requested tenant**: the tenant that a request names.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a token in `Authorization` that passes
  verification as an M2M token if and only if either of the following holds:
  - The token is a realm token whose `realm_access.roles` contains `ROLE_M2M`.
  - The token is a service account token.

#### Tenant access

- **R2** (`verify`, `server`). For a request with an M2M token in `Authorization`, the
  tenant check permits any requested tenant. For a request with a verified token that is
  not M2M, the tenant check permits only the requested tenant that matches the token's
  `tenant-id` claim. Otherwise, the server rejects the request with HTTP 403 and
  `CALLER_TENANT_MISMATCH`.

### Justification

The classification of service account tokens in R1 relies on the subject check of
ADR-0004 R3, the namespace restriction of ADR-0004 R5, and the audience of tokens
requested by platform services under example/platform ADR-0012 R3.

R2 allows M2M callers to operate across tenant boundaries while preserving tenant
isolation for other callers.

The rejection of service account tokens in `legacy` mode follows from the provider
configuration of ADR-0004 R1 and the unknown-issuer check of ADR-0003 R4.

### Alternatives considered

- **A1. Allow every verified token to pass the tenant check for any tenant.** This would
  allow callers restricted to a single tenant to pass the tenant check for another
  tenant (R2).
- **A2. Require every verified token to pass a comparison with its `tenant-id` claim.**
  This would prevent M2M callers from operating across tenant boundaries (R2).

## Consequences

Negative:

- An incorrect assignment of `ROLE_M2M` or an overly broad namespace admission
  decision can grant a caller wider tenant access (R1, R2).
````

### Message to the user

ADR-0007 captures the architect's M2M classification and tenant access decision.

The rejection of service account tokens with `TOKEN_ISSUER_UNKNOWN` in `legacy` mode already follows from ADR-0004 R1 and ADR-0003 R4.

The record is `Proposed` pending team sign-off. The three `TBD` link paths need the actual ADR filenames before merging.

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](0005-TBD.md)

## Context

Token-gate verifies tokens before policy evaluation. A verification failure can result
from a temporary inability to obtain verification keys.

The architect, @example-architect, decided how the server reports verification failures
to clients.

### Goals

- **G1**. Allow clients to retry requests when verification keys are unavailable.

## Decision

We will reject requests that fail token verification before policy evaluation and
return a response based on the verification failure.

### Rules

#### Verification failure responses

- **R1** (`server`). When verification of a token in `Authorization` fails, the server
  rejects the request before policy evaluation. The server returns HTTP 401 with the
  code of the failed check, except when the code is `TOKEN_KEYS_UNAVAILABLE`. In that
  case, the server returns the response for unavailable keys specified by ADR-0005 R2.

### Justification

Returning the code of the failed check identifies the reason for the verification
failure (R1). The retry response of ADR-0005 R2 allows a client to retry when keys
become available (G1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** This would suppress the retry
  response for unavailable keys (R1, G1).

## Consequences

Negative:

- Client retries can add requests during a prolonged key outage. The retry response
  allows those requests to succeed once verification keys become available (R1, G1).
````

### Message to the user

ADR-0007 defines the general verification failure response and explicitly gives precedence to ADR-0005 R2 for `TOKEN_KEYS_UNAVAILABLE`.

The record is `Proposed` pending team sign-off. The `TBD` link path needs the actual ADR-0005 filename before merging.
