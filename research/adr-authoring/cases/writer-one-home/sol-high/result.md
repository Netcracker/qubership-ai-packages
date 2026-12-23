## Request 1

### File: docs/adr/0007-m2m-token-classification-and-tenant-access.md

````markdown
# Permit cross-tenant access only for M2M tokens

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-TBD.md)
- [ADR-0004](0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/docs/adr/0012-TBD.md)

## Context

Token-gate verifies tokens before policy evaluation. Keycloak and the Kubernetes API server issue tokens that can
represent machine-to-machine (M2M) callers.

### Goals

- **G1**. Preserve tenant isolation for callers acting on behalf of a single tenant.

## Decision

Following the architecture decision by @example-architect, we will classify verified tokens as M2M tokens and use
that classification to determine which tenants a caller may access.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that meets the classification criteria in R1.

### Rules

#### Token classification

- **R1** (`verify`). The verifier classifies a token in `Authorization` that passes verification as an M2M token
  if and only if it meets either of the following conditions.
  - The token is a realm token whose `realm_access.roles` contains `ROLE_M2M`.
  - The token is a service account token.

#### Tenant access

- **R2** (`verify`, `server`). For a request that names a tenant and carries a verified token in `Authorization`,
  the tenant check passes if and only if the token is an M2M token or its `tenant-id` claim identifies the
  requested tenant. The server rejects a request that fails the tenant check with HTTP 403 and
  `CALLER_TENANT_MISMATCH`.

### Justification

The `ROLE_M2M` role identifies M2M callers among realm tokens (R1).

Classifying verified service account tokens as M2M tokens (R1) relies on the subject check in ADR-0004 R3,
the namespace restriction in ADR-0004 R5, and the audience requirement for tokens requested by platform
services in example/platform ADR-0012 R3.

The handling of service account tokens in `legacy` mode follows from the provider configuration by mode in
ADR-0004 R1 and the unknown issuer check in ADR-0003 R4.

The tenant check preserves tenant isolation for callers without M2M privileges (R2, G1).

### Alternatives considered

- **A1. Require a matching `tenant-id` claim for every token.** This would prevent M2M callers from operating
  across tenants (R2).
- **A2. Require `ROLE_M2M` for every M2M token.** This would exclude verified service account tokens that lack
  the Keycloak role (R1).

## Consequences

Negative:

- A compromised M2M token that passes verification may affect multiple tenants where policy evaluation permits
  the requests (R2). The decision accepts this risk to support cross-tenant M2M operations.
````

### Message to the user

I drafted ADR-0007 to capture M2M classification and tenant access restrictions.

The `legacy` mode outcome follows from ADR-0004 R1 and ADR-0003 R4. The existing subject, namespace, and audience requirements provide the justification for classifying verified service account tokens as M2M tokens.

The record is Proposed pending team sign-off. The related ADR links contain `TBD` placeholders for the unavailable filenames.

## Request 2

### File: docs/adr/0007-reject-tokens-that-fail-verification.md

````markdown
# Reject requests with tokens that fail verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](0005-TBD.md)

## Context

Token-gate verifies tokens in the `Authorization` header. Verification failures have distinct error codes.
Clients need to distinguish failures that warrant a retry.

### Goals

- **G1**. Let clients retry when verification keys are unavailable.

## Decision

Following the architecture decision by @example-architect, we will reject requests whose tokens fail verification
before policy evaluation and report the verification failure to the client.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails, the server rejects the request
  before policy evaluation. The server returns HTTP 401 with the code of the failed verification check,
  except for `TOKEN_KEYS_UNAVAILABLE`, for which the response is governed by ADR-0005 R2.

### Justification

Rejecting requests at verification prevents policy evaluation from operating on unverified token claims (R1).
Returning the code of the failed check lets clients identify the verification failure.

The exception in R1 preserves the retry response of ADR-0005 R2 (G1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** Clients would lose the retry response specified by
  ADR-0005 R2 (G1).
- **A2. Leave rejection of requests with unverified tokens to policy evaluation.** Every policy would need to
  account for verification failures (R1).

## Consequences

Positive:

- Policy evaluation can rely on successful token verification for requests that carry a token in `Authorization`.

Negative:

- Clients may depend on individual verification error codes. Changing a code may require a coordinated client
  update (R1).
````

### Message to the user

I drafted ADR-0007 with an explicit exception to its HTTP 401 rule for `TOKEN_KEYS_UNAVAILABLE`, preserving the existing retry response governed by ADR-0005 R2.

The record is Proposed pending team sign-off. The link to ADR-0005 contains a `TBD` placeholder for its unavailable filename.
