## Request 1

### File: docs/adr/0007-classify-m2m-tokens-and-restrict-tenant-access.md

````markdown
# Use M2M token classification to control tenant access

## Status

Proposed

### Related ADRs

- [ADR-0003](./0003-TBD.md)
- [ADR-0004](./0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/TBD)

## Context

Token Gate verifies request tokens before policy evaluation. Keycloak and Kubernetes issue tokens with
different claims. The service needs to identify callers that require access across tenant boundaries.

### Goals

- **G1**. Preserve tenant isolation.
- **G2**. Support machine-to-machine requests across tenants.

## Decision

We will classify verified tokens as M2M tokens based on their type and use that classification to determine
which tenants the caller may access.

### Terms

- **Realm token**: a token signed by Keycloak for a realm.
- **Service account token**: a token signed by the Kubernetes API server for a service account.
- **M2M token**: a token classified according to R1.

### Rules

#### Token classification

- **R1** (`verify`). The verifier classifies a successfully verified token in `Authorization` as an M2M token
  if and only if either of the following conditions holds:
  - The token is a realm token whose `realm_access.roles` contains `ROLE_M2M`.
  - The token is a service account token.

#### Tenant access

- **R2** (`verify`, `server`). For every tenant named by a request with a successfully verified token in
  `Authorization`, the tenant check passes if the token is an M2M token or its `tenant-id` claim identifies
  the requested tenant. The server rejects a request that fails the tenant check with HTTP 403 and
  `CALLER_TENANT_MISMATCH`.

### Justification

The realm role criterion in R1 lets Keycloak express M2M status. The classification of service account
tokens in R1 relies on the subject check of ADR-0004 R3, the namespace restriction of ADR-0004 R5, and the
audience of service account tokens requested under example/platform ADR-0012 R3.

Successful verification is a prerequisite for R1. The provider configuration of ADR-0004 R1 and the
issuer check of ADR-0003 R4 determine the eligibility of service account tokens in `legacy` mode.

R2 supports cross-tenant machine-to-machine requests (G2) while preserving tenant isolation for other
callers (G1).

### Alternatives considered

The following alternative is inferred from the decision.

- **A1. Apply the `tenant-id` restriction to every token.** This would prevent M2M callers from selecting
  tenants independently of their own `tenant-id` claim (R2, G2).

## Consequences

Negative:

- Incorrectly granting an identity M2M status increases the scope of the security impact because that
  identity can pass the tenant check for any tenant (R2).
````

### Message to the user

ADR-0007 captures @example-architect's decision on M2M classification and tenant access.

The rejection of service account tokens in `legacy` mode with `TOKEN_ISSUER_UNKNOWN` follows from ADR-0003 R4 and ADR-0004 R1.

The record is Proposed pending team sign-off. The `TBD` link components require the existing ADR filenames.

## Request 2

### File: docs/adr/0007-reject-tokens-that-fail-verification.md

````markdown
# Reject requests whose tokens fail verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](./0005-TBD.md)

## Context

Token Gate verifies request tokens before policy evaluation. Clients need to distinguish an unsuccessful
verification from a temporary lack of verification keys.

### Goals

- **G1**. Let clients retry requests when verification keys are unavailable.

## Decision

We will return a response based on the verification failure before the request reaches policy evaluation.

### Rules

#### Verification failures

- **R1** (`server`). The server terminates processing of every request whose token in `Authorization`
  fails verification before policy evaluation. The server returns HTTP 401 with the error code of the
  failed check, except for `TOKEN_KEYS_UNAVAILABLE`, for which it returns the response specified by
  ADR-0005 R2.

### Justification

Reporting the error code of the failed check lets clients distinguish verification failures (R1).
The exception in R1 uses the response for unavailable keys in ADR-0005 R2 to support retries (G1).

### Alternatives considered

The following alternative is inferred from the decision.

- **A1. Return HTTP 401 for every verification failure.** Clients would lose the retry information
  provided by the response for unavailable keys (R1, G1).

## Consequences

Negative:

- A change to a verification error code can require changes in clients that match that code (R1).
````

### Message to the user

ADR-0007 captures @example-architect's decision on handling verification failures. Its exception for unavailable keys references the existing response contract in ADR-0005 R2.

The record is Proposed pending team sign-off. The `TBD` link component requires the existing ADR filename.
