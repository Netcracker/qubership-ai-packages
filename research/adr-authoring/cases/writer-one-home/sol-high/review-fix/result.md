## Request 1

### File: docs/adr/0007-m2m-token-tenant-access.md

````markdown
# Allow M2M tokens to access any tenant subject to policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0004](0004-TBD.md)
- [example/platform ADR-0012](<TBD-platform-ADR-0012-URL>)

## Context

Token-gate verifies tokens before policy evaluation. It serves callers that use realm tokens and callers that use service account tokens.

These callers need different scopes of tenant access.

## Decision

We will classify verified tokens as M2M according to their type and roles. The classification determines whether the caller is subject to the tenant restriction.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **verified token**: a token in `Authorization` that has passed verification.
- **M2M token**: a verified token that meets R1 or R2.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a verified realm token as an M2M token if and only if `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies every verified service account token as an M2M token.

#### Tenant access

- **R3** (`server`). For a request with a verified M2M token, the server permits any requested tenant to pass the tenant check. For a request with any other verified token, the server permits only the tenant identified by the token's `tenant-id` claim. If the tenant check fails, the server rejects the request with HTTP 403 and `CALLER_TENANT_MISMATCH`.

### Justification

The `ROLE_M2M` role identifies realm tokens eligible for access across tenants (R1).

Classifying verified service account tokens as M2M (R2) relies on the subject check of ADR-0004 R3 and the namespace restriction of ADR-0004 R5. For tokens requested by platform services, it also relies on the audience requirement of example/platform ADR-0012 R3.

The tenant check preserves tenant isolation for callers without M2M access (R3).

### Alternatives considered

- **A1. Require every verified token to pass the `tenant-id` claim check.** This would prevent M2M callers from using one token across tenants (R3).

## Consequences

Negative:

- Compromise of an M2M token can affect multiple tenants wherever policy permits the requested operation (R3).
````

### Message to the user

ADR-0007 records the M2M classification and tenant access decision.

The `TOKEN_ISSUER_UNKNOWN` result in `legacy` mode already follows from ADR-0004 R1 and ADR-0003 R4.

The record is `Proposed` pending team sign-off. Is @example-architect also the ADR owner? The related ADR link targets need their actual filenames and URL before merging.

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1.

### Related ADRs

- [ADR-0005](0005-TBD.md)

## Context

Token-gate verifies each request's token before policy evaluation. Verification can fail because of the token itself or because the keys required for verification are unavailable.

### Goals

- **G1**. Allow clients to retry requests when verification keys are unavailable.

## Decision

We will reject requests that fail token verification before policy evaluation and distinguish verification failures from unavailable keys in the HTTP response.

### Rules

#### Verification failures

- **R1** (`server`). When a token in `Authorization` fails verification, the server ends the request before policy evaluation. The server returns HTTP 401 with the code of the failed verification check, except for `TOKEN_KEYS_UNAVAILABLE`, for which it returns the response specified by ADR-0005 R2.

### Justification

Returning the code of the failed verification check lets clients identify the cause of rejection (R1). The exception preserves the response for unavailable keys under ADR-0005 R2 so that clients can retry (G1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** This would prevent clients from receiving the retry response when verification keys are unavailable (G1, R1).

## Consequences

Negative:

- Verification error codes form part of the HTTP API contract. Changing them can affect existing clients (R1).
````

### Message to the user

ADR-0007 establishes the general verification failure response and explicitly references the retry exception in ADR-0005 R2. ADR-0003 R4 and ADR-0004 R3 are consistent with the new rule.

The record is `Proposed` pending team sign-off. Is @example-architect also the ADR owner? The related ADR link needs its actual filename before merging.
