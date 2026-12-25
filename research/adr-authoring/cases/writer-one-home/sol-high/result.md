## Request 1

### File: docs/adr/0007-tenant-access-by-token-type.md

````markdown
# Allow only M2M tokens to name a tenant other than their own

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [ADR-0005](0005-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/docs/adr/0012-TBD.md)

## Context

`token-gate` verifies the token in `Authorization` before policy evaluation. Keycloak and the Kubernetes API server
identify callers in different ways.

### Goals

- **G1**. Prevent a caller using a token that is not M2M from reaching another tenant.

### Premises

- **P1** (R2, R3). The audience guarantee in example/platform ADR-0012 R3 covers service account tokens that platform
  services request. If the platform issued those tokens for another audience, `token-gate` could classify a token
  intended for another service as M2M and allow it to name any tenant.

## Decision

We will classify verified tokens as M2M by token type and, for realm tokens, by role. We will restrict all other
verified tokens to the tenant named in their `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a verified token in `Authorization` that meets R1 or R2.
- **requested tenant**: the tenant that the request names.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as M2M if and only if
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies every verified service account token in `Authorization` as M2M.

#### Tenant access

- **R3** (`verify`, `server`). For a verified token in `Authorization`, the tenant check permits any requested
  tenant if the token is M2M. Otherwise, the check permits only the tenant named by the token's `tenant-id` claim.
  For any other requested tenant, the server rejects the request with HTTP 403 and `CALLER_TENANT_MISMATCH`.

### Justification

The architect, @example-architect, based R2 on the subject check in ADR-0004 R3, the namespace check in ADR-0004 R5,
and the audience guarantee in example/platform ADR-0012 R3. Together they constrain which service accounts can use
the platform's tokens for cross-tenant requests (R2, R3).

For a service account token in `legacy` mode, the provider configuration in ADR-0004 R1 and the issuer check in
ADR-0003 R4 determine the verification result. R2 applies only after verification succeeds.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. The tenant check governs which tenant a request may name. Policy evaluation still determines whether to allow the operation.

I used `TBD` for the related records’ filename suffixes. What are the exact filenames and titles for ADR-0003, ADR-0004, ADR-0005, and example/platform ADR-0012? I also assumed the platform repository uses GitHub and `docs/adr/`. What is the canonical link to its record?

## Request 2

### File: docs/adr/0007-token-verification-failures.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [ADR-0005](0005-TBD.md)

## Context

`token-gate` checks the token in `Authorization` before policy evaluation. Verification can fail because the
verifier cannot obtain the keys it needs to check the token.

### Goals

- **G1**. Prompt the client to retry when verification fails because keys are unavailable.

## Decision

We will reject requests that fail token verification before policy evaluation. We will return HTTP 401 with the
failed check's code, except when the verifier reports that keys are unavailable.

### Rules

#### Verification failures

- **R1** (`server`). If the token in `Authorization` fails verification, the server rejects the request before
  policy evaluation.
- **R2** (`server`). If the token in `Authorization` fails verification, the server returns HTTP 401 with the
  code of the failed check. The exception is `TOKEN_KEYS_UNAVAILABLE`, for which the server returns the response
  specified by ADR-0005 R2. This exception applies only while ADR-0005 R2 binds the change.

### Justification

When the verifier lacks keys, the client can retry the same request after the keys become available. The response
specified by ADR-0005 R2 signals that the client should retry (G1, R2).
````

### Message to the user

I drafted ADR-0007 as `Proposed`. ADR-0007 R1 applies to every verification failure. The exception in ADR-0007 R2 affects only the HTTP response and lasts only while ADR-0005 R2 binds the change.

I used `TBD` for the related records’ filename suffixes. What are the exact filenames and titles for ADR-0003, ADR-0004, and ADR-0005?
