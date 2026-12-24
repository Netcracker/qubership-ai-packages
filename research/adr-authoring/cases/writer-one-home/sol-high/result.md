## Request 1

### File: docs/adr/0007-use-m2m-status-to-limit-tenant-access.md

````markdown
# Use M2M status to limit which tenants a verified token can access

## Status

Proposed

### Related ADRs

- [ADR-0004](https://github.com/example/token-gate/search?q=path%3Adocs%2Fadr%2F0004&type=code)
- [example/platform ADR-0012](https://github.com/example/platform/search?q=path%3Adocs%2Fadr%2F0012&type=code)

## Context

Keycloak signs realm tokens for a realm. The Kubernetes API server signs service account tokens for a service account.
The two issuers provide different evidence that a caller can act across tenants.

### Goals

- **G1**. Prevent a caller without M2M privileges from accessing another tenant.

### Premises

- **P1** (R2, R3). The audience requirement in example/platform ADR-0012 R3 covers service account tokens that
  platform services request. The decision relies on every service account token that token-gate accepts having
  `netcracker` as an audience. If token-gate accepts a token issued solely for another audience, R2 and R3 let
  its caller name any tenant.

## Decision

We will classify verified tokens in `Authorization` as M2M by realm role or service account identity. We will use
that classification to decide which tenants a caller may name.

### Terms

- **M2M token**: a verified token in `Authorization` that meets R1 or R2.
- **Requested tenant**: the tenant that the request names.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as M2M if and only if
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies every verified service account token in `Authorization` as M2M.

#### Tenant access

- **R3** (`verify`, `server`). For a verified token in `Authorization`, the verifier permits any requested tenant
  if the token is M2M. Otherwise, it permits only the tenant identified by the token's `tenant-id` claim.
  If the verifier rejects the requested tenant, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The architect relied on the service account subject check in ADR-0004 R3, the namespace check in ADR-0004 R5,
and the audience premise P1 to grant M2M privileges to every verified service account token (R2, R3).
For realm tokens, the role check limits cross-tenant access to callers with an explicit grant (R1, R3, G1).

## Open points

- **O1.** Can token-gate accept a service account token issued solely for an audience other than `netcracker`?
  @example-architect decides whether R2 and R3 can rely on P1. A check against the deployed service and Kubernetes
  API server must show whether token-gate rejects such a token from a service account in a listed namespace.
````

### Message to the user

ADR-0007 is proposed pending confirmation of the audience boundary. The platform chart controls the tokens its services request. Can token-gate also accept a service account token issued solely for another audience?

I treated a missing `tenant-id` as matching no tenant for a non-M2M token. Is HTTP 403 with `CALLER_TENANT_MISMATCH` the intended response in that case?

The `legacy` outcome follows from the provider configuration in ADR-0004 R1 and the unknown-issuer check in ADR-0003 R4. Those accepted rules already cover it.

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject requests with unverified tokens before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003](https://github.com/example/token-gate/search?q=path%3Adocs%2Fadr%2F0003&type=code)
- [ADR-0005](https://github.com/example/token-gate/search?q=path%3Adocs%2Fadr%2F0005&type=code)

## Context

The verifier can fail to establish a token's validity because it lacks the provider's keys. ADR-0003 R9
defines when the verifier reports `TOKEN_KEYS_UNAVAILABLE`.

### Goals

- **G1**. Let clients recognize when to retry a request because verification keys are unavailable.

## Decision

We will reject requests that fail token verification before policy evaluation. We will report the failed check
to the client, with a separate response for unavailable keys.

### Rules

#### Verification failures

- **R1** (`server`). If the token in `Authorization` fails verification, the server rejects the request without
  evaluating policy.
- **R2** (`server`). If the token in `Authorization` fails verification, the server returns HTTP 401 with the
  error code of the failed check, except when the verifier reports `TOKEN_KEYS_UNAVAILABLE`. In that case,
  the server returns the response specified by ADR-0005 R2.

### Justification

The response in ADR-0005 R2 gives clients a retry interval when the verifier lacks keys (R2, G1).
````

### Message to the user

ADR-0007 is proposed. It covers rejection before policy evaluation and the HTTP 401 response for verification failures. The exception points to ADR-0005 R2 for the retry response, keeping the status and delay in one place.
