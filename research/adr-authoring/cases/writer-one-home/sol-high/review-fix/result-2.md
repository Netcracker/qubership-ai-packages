## Request 1

### File: docs/adr/0007-m2m-token-classification-and-tenant-access.md

````markdown
# Allow requests across tenants only for M2M tokens

## Status

Proposed

### Owner

`@example-architect`

### Participants and approvers

- Architect, `@example-architect`, approves R1 to R3.

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/TBD/0012-TBD.md)

## Context

Token Gate verifies tokens issued by Keycloak and the Kubernetes API server.
The distinction between M2M and other callers determines which tenants a
caller can target.

## Decision

We will classify verified tokens by their type and realm roles, and use the
M2M classification to determine permitted tenants.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs
  for a service account.
- **M2M token**: a token classified as M2M under R1 or R2.
- **Requested tenant**: the tenant targeted by the request.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a verified realm token in
  `Authorization` as M2M if and only if its `realm_access.roles` contains
  `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies every verified service account
  token in `Authorization` as M2M.

#### Tenant access

- **R3** (`server`). A request with a verified token in `Authorization`
  passes the tenant check in either of the following cases:
  - The token is an M2M token, for any requested tenant.
  - The requested tenant matches the token's `tenant-id` claim.

  Otherwise, the server rejects the request with HTTP 403 and
  `CALLER_TENANT_MISMATCH`.

### Justification

The realm role provides an explicit basis for identifying M2M callers
among realm tokens (R1).

The service account subject check of ADR-0004 R3, the namespace restriction
of ADR-0004 R5, and the audience contract of example/platform ADR-0012 R3
provide the basis for treating verified service account tokens as M2M (R2).

In `legacy` mode, the provider configuration rule of ADR-0004 R1 and the
unknown-issuer check of ADR-0003 R4 govern service account tokens before
M2M classification (R2).

Restricting tenant selection by token classification preserves tenant
isolation for other callers while allowing M2M callers to operate across
tenants (R3).

### Alternatives considered

- **A1. Require `ROLE_M2M` for every M2M token.** Service account tokens
  without realm roles would lose M2M classification (R2).
- **A2. Require a matching `tenant-id` claim for every request.** M2M
  callers would need a tenant-specific token for each tenant they target
  (R3).
- **A3. Permit every verified token to target any tenant.** Callers outside
  the M2M classification could cross tenant boundaries (R3).

## Consequences

Positive:

- Services operating across multiple tenants can reuse an M2M token for
  tenant selection (R3).

Negative:

- A compromised M2M credential can affect multiple tenants where policy
  evaluation permits the requests (R3). Protecting M2M credentials is
  therefore important to tenant isolation.
````

### Message to the user

ADR-0007 records the M2M classification and tenant access decision. The `TOKEN_ISSUER_UNKNOWN` result in `legacy` mode already follows from ADR-0004 R1 and ADR-0003 R4.

I've used `@example-architect` as the owner. The record is Proposed pending team sign-off. The related ADR links contain filename placeholders that need resolving before merge.

## Request 2

### File: docs/adr/0007-reject-requests-on-token-verification-failure.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Owner

`@example-architect`

### Participants and approvers

- Architect, `@example-architect`, approves R1.

### Related ADRs

- [ADR-0005](0005-TBD.md)

## Context

Token Gate verifies the token of each request before policy evaluation.
Verification can fail because the token is invalid or because the keys
needed to verify it are unavailable.

### Goals

- **G1**. Let clients identify verification failures for which they should
  retry the request.

## Decision

We will reject requests whose tokens fail verification before policy
evaluation and return an HTTP response appropriate to the verification
failure.

### Rules

#### Verification failures

- **R1** (`server`). When a token in `Authorization` fails verification,
  the server rejects the request before policy evaluation. The server
  returns HTTP 401 with the code of the check that failed, except when
  verification returns `TOKEN_KEYS_UNAVAILABLE`. In that case, the server
  returns the response specified by ADR-0005 R2.

### Justification

Returning the code of the failed check lets the client identify the cause
of rejection (R1). Rejecting the request before policy evaluation prevents
policy decisions based on unverified tokens (R1).

Key availability can change between requests. The retry response of
ADR-0005 R2 allows the client to attempt verification again (R1, G1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** This would
  discard the retry response for unavailable keys (R1, G1).
- **A2. Continue to policy evaluation after verification fails.** This
  would allow policy evaluation to receive requests whose tokens failed
  verification (R1).

## Consequences

Negative:

- Clients that need to distinguish HTTP 401 verification failures must
  inspect the error code in addition to the HTTP status (R1).
- Retries add requests to the service while keys remain unavailable (G1).
````

### Message to the user

ADR-0007 records the general verification failure response and explicitly preserves the exception governed by ADR-0005 R2. The decision is consistent with the existing rules.

I've used `@example-architect` as the owner and Proposed as the status pending team sign-off. The ADR-0005 link needs its actual filename before merge.
