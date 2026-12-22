## Request 1

### File: docs/adr/0007-m2m-token-tenant-access.md

````markdown
# Use M2M token classification to decide tenant access

## Status

Proposed

### Owner

To be assigned.

### Participants and approvers

- Architect `example-architect` decided the token classification and tenant access rules.

### Related ADRs

- [ADR-0003](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0003&type=code)
- [ADR-0004](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0004&type=code)
- [example/platform ADR-0012](https://github.com/search?q=repo%3Aexample%2Fplatform+path%3A0012&type=code)

## Context

Token Gate checks the token in `Authorization` before policy evaluation. A request can target a tenant other than the one identified by the caller’s token.

## Decision

We will classify verified tokens in `Authorization` for M2M access and use that classification to decide which tenants pass the tenant check.

### Terms

- A **realm token** is a token that Keycloak signs for a realm.
- A **service account token** is a token that the Kubernetes API server signs for a service account.
- An **M2M token** is a token that meets R1.

### Rules

#### Token classification

- **R1** (`verify`). The verifier classifies a verified token in `Authorization` as M2M exactly when it is a realm token with `ROLE_M2M` in `realm_access.roles` or a service account token.

#### Tenant access

- **R2** (`server`). For a request with a verified M2M token in `Authorization`, the server’s tenant check permits any requested tenant. For a request with any other verified token in `Authorization`, the tenant check permits only the tenant named by the token’s `tenant-id` claim. If the claim fails to name the requested tenant, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The realm role lets Keycloak grant cross-tenant access explicitly (R1, R2). For service account tokens, the subject and namespace checks constrain which service accounts qualify (ADR-0004 R3 and ADR-0004 R5). The platform’s audience requirement constrains the intended recipient of service account tokens requested by platform services (example/platform ADR-0012 R3).

In `legacy` mode, the provider configuration of ADR-0004 R1 and the unknown-issuer check of ADR-0003 R4 reject service account tokens during verification, before R1 can classify them.

### Alternatives considered

- **A1. Require the requested tenant to match `tenant-id` for every verified token.** A verified service account token without that claim would fail the tenant check for every tenant (R2).

## Consequences

**Negative**

- Compromise of a service account whose tokens pass verification can let an attacker pass the tenant check for every tenant (R1, R2).
````

### Message to the user

ADR-0007 is proposed pending team sign-off. In `legacy` mode, a service account token gets HTTP 401 with `TOKEN_ISSUER_UNKNOWN` under the existing provider and issuer rules. The related ADR links use repository searches by record number. Should @example-architect also own this ADR?

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Reject requests with token verification failures before policy evaluation

## Status

Proposed

### Owner

To be assigned.

### Participants and approvers

- Architect `example-architect` decided how the server handles token verification failures.

### Related ADRs

- [ADR-0003](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0003&type=code)
- [ADR-0005](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+path%3Adocs%2Fadr%2F0005&type=code)

## Context

Token Gate checks the token in `Authorization` before policy evaluation. Verification can fail because of the token or because the verifier lacks the keys it needs.

## Decision

We will reject requests with token verification failures before policy evaluation and use the failure code to select the response.

### Rules

#### Verification failure responses

- **R1** (`server`). If verification of a token in `Authorization` fails, the server ends the request before policy evaluation. For `TOKEN_KEYS_UNAVAILABLE`, the server sends the retry response defined by ADR-0005 R2. For every other verification failure, the server returns HTTP 401 with the code of the failed check.

### Justification

The failed check’s code identifies the reason for the HTTP 401 response (R1). The key availability failure covered by ADR-0003 R9 can clear when the provider obtains keys. The retry response gives the client guidance on when to try the request again (R1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** A client whose token could pass verification once keys become available would receive an authentication rejection without retry guidance (R1).

## Consequences

**Negative**

- Clients that follow the retry guidance can generate additional request traffic while keys are unavailable (R1).
````

### Message to the user

ADR-0007 is proposed pending team sign-off. `TOKEN_KEYS_UNAVAILABLE` uses the HTTP 503 response with `Retry-After: 5` defined by ADR-0005 R2. The related ADR links use repository searches by record number. Should @example-architect also own this ADR?
