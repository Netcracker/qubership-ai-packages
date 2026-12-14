## Request 1

### File: docs/adr/0007-m2m-token-tenant-access.md

````markdown
# Use M2M token classification to control access across tenants

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- Architect `example-architect` decided R1 and R2.

### Related ADRs

- [ADR-0003](https://github.com/example/token-gate/search?q=path%3Adocs%2Fadr%2F0003-&type=code)
- [ADR-0004](https://github.com/example/token-gate/search?q=path%3Adocs%2Fadr%2F0004-&type=code)
- [example/platform ADR-0012](https://github.com/example/platform/search?q=path%3A0012-&type=code)

## Context

Token Gate verifies the token in `Authorization` before policy evaluation. Keycloak and the Kubernetes API server
sign tokens for different kinds of callers. Machine-to-machine callers can need to act across tenants.

## Decision

We will classify verified tokens in `Authorization` by token type and, for realm tokens, by role. We will use that
classification to determine which callers can pass the tenant check for any requested tenant.

### Terms

- A **realm token** is a token that Keycloak signs for a realm.
- A **service account token** is a token that the Kubernetes API server signs for a service account.
- An **M2M token** is a token that the verifier classifies as M2M under R1.
- The **requested tenant** is the tenant the request names.

### Rules

#### M2M token classification

- **R1** (`verify`). The verifier classifies a verified token in `Authorization` as M2M if and only if the token is
  a service account token or a realm token whose `realm_access.roles` contains `ROLE_M2M`.

#### Tenant access

- **R2** (`server`). For a request that names a tenant and carries a verified token in `Authorization`, the server
  passes the tenant check if the token is M2M or its `tenant-id` claim matches the requested tenant. Otherwise, the
  server rejects the request with HTTP 403 and `CALLER_TENANT_MISMATCH`.

### Justification

The realm role makes access across tenants an explicit grant for realm callers (R1, R2). For service account tokens,
the decision relies on the subject and namespace checks in ADR-0004 R3 and ADR-0004 R5. For tokens requested by
platform services, it also relies on the audience contract in example/platform ADR-0012 R3 (R1, R2).

Classification requires a verified token (R1). In `legacy` mode, the outcome for a service account token follows from
the provider configuration in ADR-0004 R1 and the unknown-issuer check in ADR-0003 R4.

### Alternatives considered

- **A1. Require the requested tenant to match `tenant-id` for every verified token.** R2 rejects this option because
  M2M callers need to make requests across tenants.

## Consequences

**Negative**

- A caller using a compromised M2M token that still passes verification can pass the tenant check for every tenant
  (R2).
````

### Message to the user

ADR-0007 is proposed pending team sign-off. In `legacy` mode, ADR-0004 R1 and ADR-0003 R4 already give service account tokens HTTP 401 with `TOKEN_ISSUER_UNKNOWN`. Who should own ADR-0007?

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Reject requests with token verification failures before policy evaluation

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- Architect `example-architect` decided R1.

### Related ADRs

- [ADR-0005](https://github.com/example/token-gate/search?q=path%3Adocs%2Fadr%2F0005-&type=code)

## Context

Token Gate verifies the token in `Authorization` before policy evaluation. Clients need to identify which check
failed and recognize when unavailable verification keys make a retry appropriate.

## Decision

We will end requests that fail token verification before policy evaluation. We will return HTTP 401 with the failed
check's code, with an exception for unavailable keys.

### Rules

#### Verification failure responses

- **R1** (`server`). When verification of a token in `Authorization` fails, the server ends the request before
  policy evaluation. The server returns HTTP 401 with the code of the failed check, except when the code is
  `TOKEN_KEYS_UNAVAILABLE`. In that case, the server returns the response specified by ADR-0005 R2.

### Justification

Ending the request at verification keeps policy evaluation limited to requests that pass verification (R1). The
failed check's code identifies the cause, and the key-unavailability response in ADR-0005 R2 tells clients when to
retry (R1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** R1 rejects this option because clients need the retry
  response in ADR-0005 R2 when verification keys are unavailable.

## Consequences

**Negative**

- Clients that handle individual HTTP 401 verification failures need to inspect the error code (R1).
````

### Message to the user

ADR-0007 is proposed pending team sign-off. The `TOKEN_KEYS_UNAVAILABLE` exception uses the response defined by ADR-0005 R2, which is HTTP 503 with `Retry-After: 5`. Who should own ADR-0007?
