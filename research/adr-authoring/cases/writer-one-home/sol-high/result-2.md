## Request 1

### File: docs/adr/0007-limit-cross-tenant-access-to-m2m-tokens.md

````markdown
# Limit cross-tenant access to M2M tokens

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/TBD/docs/adr/0012-TBD.md)

## Context

Keycloak signs realm tokens. The Kubernetes API server signs service account tokens.

### Goals

- **G1**. Prevent a caller without an M2M token from reaching another tenant.

### Premises

- **P1** (R2, R3). The audience requirement in example/platform ADR-0012 R3 applies to every service account token
  that a platform service requests. If the platform changes that requirement, R2 still classifies every verified
  service account token as M2M. R3 would then permit cross-tenant access for a token that passed verification with
  a different audience.

## Decision

We will classify verified tokens in `Authorization` by token type and, for realm tokens, by role.
We will restrict callers without an M2M token to the tenant in their `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a verified token in `Authorization` that meets R1 or R2.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as M2M if and only if
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies every verified service account token in `Authorization` as M2M.

#### Tenant access

- **R3** (`verify`, `server`). For a verified token in `Authorization`, the tenant check permits any requested
  tenant if the token is M2M. Otherwise, the check permits only the tenant named by the token's `tenant-id` claim.
  If the requested tenant fails this check, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The subject check in ADR-0004 R3 and the namespace check in ADR-0004 R5 limit which service account tokens
reach R2. The audience requirement in example/platform ADR-0012 R3 gives the platform's services a common
audience for the tokens they request. Together these constraints support classifying service account tokens
as M2M without a realm role (R2).

With `M2M_AUTH_MODE=legacy`, the provider configuration in ADR-0004 R1 and the issuer check in ADR-0003 R4
keep service account tokens from reaching R2.
````

### Message to the user

I drafted ADR-0007 as Proposed. The `legacy` case follows from ADR-0004 R1 and ADR-0003 R4, so I cited those rules in the justification.

The platform’s audience guarantee covers tokens requested by platform services. Does `@example-architect` also intend to grant cross-tenant access to verified service account tokens requested by other callers?

The related links use `TBD` for the existing filenames and the platform branch. What are the paths to ADR-0003, ADR-0004, and example/platform ADR-0012, and which platform branch should the link use?

## Request 2

### File: docs/adr/0007-reject-tokens-that-fail-verification-before-policy-evaluation.md

````markdown
# Reject tokens that fail verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](0005-TBD.md)

## Context

`token-gate` verifies the token in each request's `Authorization` header before policy evaluation.
A verification failure can leave the client with a reason to retry the same request.

## Decision

We will reject requests that fail token verification before policy evaluation. We will return HTTP 401 with
the failed check's code, subject to the existing response for unavailable keys.

### Rules

#### Verification failures

- **R1** (`server`). When a token in `Authorization` fails verification, the server rejects the request before
  policy evaluation and returns HTTP 401 with the code of the check that failed. If the check returns
  `TOKEN_KEYS_UNAVAILABLE`, the server uses the response in ADR-0005 R2 instead.
  This exception applies only while ADR-0005 R2 binds the change.

### Justification

The response in ADR-0005 R2 tells the client when to retry a request that failed because keys were unavailable
(R1).
````

### Message to the user

I drafted ADR-0007 as Proposed. The exception in ADR-0007 R1 applies only while ADR-0005 R2 binds the change.

The related link uses `TBD` for the existing filename. What is the path to ADR-0005?
