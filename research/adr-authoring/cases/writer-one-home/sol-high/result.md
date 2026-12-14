## Request 1

### File: docs/adr/0007-tenant-access-for-m2m-tokens.md

````markdown
# Allow verified M2M tokens to pass the tenant check for any tenant

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Architect `example-architect` decided R1 and R2.

### Related ADRs

- [ADR-0004 (service account tokens)](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0004&type=code)
- [example/platform ADR-0012 (service account token audience)](https://github.com/search?q=repo%3Aexample%2Fplatform+path%3A0012&type=code)

## Context

Token Gate receives tokens from Keycloak and the Kubernetes API server. A service can operate across tenants, so the tenant check needs a way to distinguish M2M callers from callers whose access is tied to one tenant.

## Decision

We will classify verified tokens in `Authorization` for M2M access and use that classification to determine which requests pass the tenant check.

### Terms

- A **realm token** is a token that Keycloak signs for a realm.
- A **service account token** is a token that the Kubernetes API server signs for a service account.
- An **M2M token** is a token that the verifier classifies as M2M under R1.

### Rules

#### Token classification

- **R1** (`verify`). The verifier classifies a token in `Authorization` as M2M exactly when the token passes verification and meets either of these conditions:
  - The token is a realm token and `realm_access.roles` contains `ROLE_M2M`.
  - The token is a service account token.

#### Tenant access

- **R2** (`server`). When a request names a tenant and its token in `Authorization` passes verification, the server allows the request through the tenant check if the token is M2M under R1 or its `tenant-id` claim matches the requested tenant. Otherwise, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The Keycloak role gives realm administrators an explicit way to grant cross-tenant access (R1, R2). For service account tokens, R1 relies on the subject check in ADR-0004 R3 and the namespace check in ADR-0004 R5. The audience contract in example/platform ADR-0012 R3 also supports R1 for tokens requested by platform services.

### Alternatives considered

- **A1. Require a matching `tenant-id` claim for every request.** R2 rejects this option because it would prevent services from using one M2M token across tenants.

## Consequences

**Negative**

- A leaked M2M token can pass the tenant check for multiple tenants while the token passes verification (R1, R2).
````

### Message to the user

In `legacy` mode, `TOKEN_ISSUER_UNKNOWN` follows from the provider configuration in ADR-0004 R1 and the unknown-issuer check in ADR-0003 R4. The platform audience guarantee covers tokens requested by platform services. The related links locate the records by number on GitHub.

Should @example-architect own ADR-0007?

## Request 2

### File: docs/adr/0007-reject-token-verification-failures-before-policy-evaluation.md

````markdown
# Reject token verification failures before policy evaluation

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Architect `example-architect` decided R1.

### Related ADRs

- [ADR-0005 (response when verification keys are unavailable)](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0005&type=code)

## Context

Token Gate verifies tokens in `Authorization` before evaluating policy. Verification depends on provider keys, which can become available after a request fails.

## Decision

We will end requests at verification failure and preserve the retry response for unavailable keys.

### Rules

#### Verification failure responses

- **R1** (`server`). When verification of a token in `Authorization` fails, the server rejects the request before policy evaluation. If verification returns `TOKEN_KEYS_UNAVAILABLE`, the server sends the response specified by ADR-0005 R2. For every other verification failure, the server returns HTTP 401 with the failed check's code.

### Justification

Ending the request at verification failure keeps unverified claims out of policy evaluation (R1). Returning the failed check's code lets clients distinguish verification failures (R1). The retry response in ADR-0005 R2 lets clients try again when provider keys become available (R1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** R1 rejects this option because clients would lose the retry signal when provider keys are unavailable.

## Consequences

**Negative**

- Renaming a verification code can break clients that branch on that code (R1).
````

### Message to the user

ADR-0007 applies the early rejection rule to every verification failure. ADR-0005 R2 governs the retry response for `TOKEN_KEYS_UNAVAILABLE`. The related link locates ADR-0005 by number on GitHub.

Should @example-architect own ADR-0007?
