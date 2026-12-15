## Request 1

### File: docs/adr/0007-classify-m2m-tokens-and-scope-tenant-access.md

````markdown
# Allow cross-tenant requests at the tenant check only for M2M tokens

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect `example-architect` decided which tokens qualify as M2M and how the tenant check uses that classification (R1 through R3).

### Related ADRs

- [ADR-0003](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0003&type=code)
- [ADR-0004](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0004&type=code)
- [example/platform ADR-0012](https://github.com/search?q=repo%3Aexample%2Fplatform+path%3A0012&type=code)

## Context

Token-gate verifies tokens in `Authorization` before policy evaluation. The tenant a request targets can differ from the tenant identified by the caller’s `tenant-id` claim.

## Decision

We will classify verified tokens as M2M using the token type and, for realm tokens, the token’s roles. We will use that classification to determine which tenants a request can target at the tenant check.

### Terms

- A **realm token** is a token that Keycloak signs for a realm.
- A **service account token** is a token that the Kubernetes API server signs for a service account.
- An **M2M token** is a verified token in `Authorization` that qualifies under R1 or R2.
- The **requested tenant** is the tenant the request targets.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as M2M if and only if `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies every verified service account token in `Authorization` as M2M.

#### Tenant check

- **R3** (`server`). For a request with a verified token in `Authorization`, the server passes the tenant check if the token is M2M or its `tenant-id` claim identifies the requested tenant. If neither condition holds, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The realm role gives Keycloak an explicit way to grant cross-tenant eligibility (R1, R3). For service account tokens, the decision relies on the subject check in ADR-0004 R3, the namespace check in ADR-0004 R5, and the audience for tokens requested by platform services in example/platform ADR-0012 R3 (R2).

In `legacy` mode, the service account provider configuration in ADR-0004 R1 and the unknown-issuer check in ADR-0003 R4 determine whether a service account token reaches classification under R2.

### Alternatives considered

- **A1. Require a `tenant-id` match for every verified token.** This would tie each M2M caller’s tenant selection to the claim in its token (R3).

## Consequences

### Negative

- An unintended grant of `ROLE_M2M` lets a realm caller pass the tenant check for every requested tenant (R1, R3).

## Open points

- **O1.** If a token outside R1 and R2 passes verification without a `tenant-id` claim, should the server return `CALLER_TENANT_MISMATCH` as R3 specifies, or use a distinct error? `example-architect` decides the response for R3.
````

### Message to the user

ADR-0007 is proposed. In `legacy` mode, a service account token gets HTTP 401 with `TOKEN_ISSUER_UNKNOWN` under ADR-0004 R1 and ADR-0003 R4. The related links use repository searches by ADR number.

I listed `@example-architect` as the proposed owner. Should that account own the record? If a non-M2M token passes verification without `tenant-id`, should the server return HTTP 403 with `CALLER_TENANT_MISMATCH` or use a distinct error?

## Request 2

### File: docs/adr/0007-reject-verification-failures-before-policy-evaluation.md

````markdown
# Reject token verification failures before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect `example-architect` decided when the server rejects a request after token verification fails and which response it returns (R1).

### Related ADRs

- [ADR-0005](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0005&type=code)

## Context

Token-gate verifies tokens in `Authorization`. Verification can fail because of the token or because the verifier lacks the keys it needs.

### Goals

- **G1**. Let clients retry when token keys are unavailable.

## Decision

We will end requests that fail token verification before policy evaluation and use the verification result to select the response.

### Rules

#### Verification failures

- **R1** (`server`). If verification of a token in `Authorization` fails, the server ends the request before policy evaluation and returns HTTP 401 with the code of the failed check. While ADR-0005 R2 binds the change, its response for `TOKEN_KEYS_UNAVAILABLE` takes precedence over the HTTP 401 response.

### Justification

Rejecting the request before policy evaluation keeps unverified tokens out of policy evaluation. Returning the failed check’s code identifies the cause of the rejection (R1). The unavailable-keys response in ADR-0005 R2 gives the client a retry signal (G1, R1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** Clients would lose the retry signal when token keys are unavailable (G1, R1).

## Consequences

### Negative

- Clients can branch on the verification codes returned with HTTP 401. Renaming a code can break those clients (R1).
````

### Message to the user

ADR-0007 is proposed. A verification failure ends the request before policy evaluation. For `TOKEN_KEYS_UNAVAILABLE`, ADR-0005 R2 supplies HTTP 503 with `Retry-After: 5`. The related link uses a repository search by ADR number.

I listed `@example-architect` as the proposed owner. Should that account own the record?
