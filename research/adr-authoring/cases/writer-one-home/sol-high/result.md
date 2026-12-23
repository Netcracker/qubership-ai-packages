## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Permit cross-tenant access only for M2M tokens

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/docs/adr/0012-TBD.md)

## Context

Token Gate verifies realm tokens and service account tokens before policy evaluation. Services need to make requests across tenants.

@example-architect decided how Token Gate identifies M2M tokens and restricts tenant access.

### Goals

- **G1**. Preserve tenant isolation for callers acting within a single tenant.

## Decision

We will identify M2M tokens during verification and exempt requests with those tokens from the tenant equality check.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a verified token that meets the classification criteria of R1.
- **Requested tenant**: the tenant that the request targets.

### Rules

#### Token classification

- **R1** (`verify`). The verifier classifies a verified token in `Authorization` as M2M if and only if it is a service account token or a realm token whose `realm_access.roles` contains `ROLE_M2M`.

#### Tenant access

- **R2** (`server`). For a request with a verified M2M token in `Authorization`, the server passes the tenant check for any requested tenant.
- **R3** (`server`). For a request with a verified non-M2M token in `Authorization`, the server passes the tenant check only if the requested tenant matches the token's `tenant-id` claim. Otherwise, the server rejects the request with HTTP 403 and `CALLER_TENANT_MISMATCH`.

### Justification

The decision to classify service account tokens as M2M relies on the subject check of ADR-0004 R3 and the namespace restriction of ADR-0004 R5 (ADR-0007 R1).

For service account tokens requested by platform services, the decision also relies on the audience specified by example/platform ADR-0012 R3 (ADR-0007 R1).

In `legacy` mode, the provider configuration of ADR-0004 R1 and the unknown-issuer handling of ADR-0003 R4 govern service account token verification before M2M classification.

The tenant check preserves tenant isolation for non-M2M callers (G1, R3).

### Alternatives considered

- **A1. Require `ROLE_M2M` for both token types.** Service account tokens without that realm role would fail to qualify as M2M (R1).
- **A2. Permit cross-tenant access for every verified token.** This would violate tenant isolation for non-M2M callers (G1, R3).

## Consequences

Negative:

- A compromised M2M credential could pass the tenant check for requests targeting every tenant (R2).
````

### Message to the user

ADR-0007 captures the architect's decision. I propose keeping its status `Proposed` until team sign-off.

Service account token rejection in `legacy` mode already follows from ADR-0004 R1 and ADR-0003 R4. Those rules remain authoritative.

The related ADR links need their existing filenames substituted for the `TBD` placeholders.

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0005](0005-TBD.md)

## Context

Token verification can fail because of a problem with the token or because the keys needed to verify it are unavailable.

@example-architect decided how Token Gate reports verification failures to clients.

### Goals

- **G1**. Allow clients to retry requests when verification keys are unavailable.

## Decision

We will reject requests that fail token verification before policy evaluation and report the verification failure to the client.

### Rules

#### Verification failure responses

- **R1** (`server`). If verification of a token in `Authorization` fails, the server rejects the request before policy evaluation. The server returns HTTP 401 with the failed check's error code, except for `TOKEN_KEYS_UNAVAILABLE`, for which it returns the response specified by ADR-0005 R2.

### Justification

The error code identifies the verification check that failed (R1).

A request that fails the key availability check of ADR-0003 R9 may succeed once the provider's keys become available. The response specified by ADR-0005 R2 lets the client retry the request (ADR-0007 R1, ADR-0007 G1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** This would suppress the retry response when verification keys are unavailable (G1, R1).

## Consequences

Negative:

- Repeated retries while verification keys remain unavailable can increase server load (R1).
````

### Message to the user

ADR-0007 records the general verification failure response and explicitly makes ADR-0005 R2 its exception. The general rule is compatible with ADR-0003 R4 and ADR-0004 R3.

The record is `Proposed` pending team sign-off. The related ADR links need their existing filenames substituted for the `TBD` placeholders.
