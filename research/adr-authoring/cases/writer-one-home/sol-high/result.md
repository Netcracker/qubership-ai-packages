## Request 1

### File: docs/adr/0007-m2m-token-classification-and-tenant-access.md

````markdown
# Classify M2M tokens and permit them to select any tenant

## Status

Proposed

### Related ADRs

- [ADR-0003](./0003-TBD.md)
- [ADR-0004](./0004-TBD.md)
- [example/platform ADR-0012](https://github.com/example/platform/blob/HEAD/docs/adr/0012-TBD.md)

## Context

Token Gate verifies the token in each request before policy evaluation.
Callers need different tenant access permissions depending on whether
they authenticate through machine-to-machine (M2M) authentication.

### Goals

- **G1**. Prevent unauthorized access across tenants.

## Decision

We will classify verified tokens as M2M tokens according to their type
and claims, and restrict tenant access according to that classification.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs
  for a service account.
- **M2M token**: a verified token that meets R1 or R2.

### Rules

#### M2M token classification

- **R1** (`verify`). A verified realm token in `Authorization` is an M2M
  token if and only if `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). Every verified service account token in
  `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). The tenant check permits a request with an M2M
  token in `Authorization` to name any tenant.
- **R4** (`verify`, `server`). The tenant check permits a request with
  a verified non-M2M token in `Authorization` to name only the tenant
  in its own `tenant-id` claim. The server rejects a request for any
  other tenant with HTTP 403 and `CALLER_TENANT_MISMATCH`.

### Justification

The realm role identifies callers that need M2M privileges (R1).

Classifying verified service account tokens as M2M tokens (R2) relies
on the subject check of ADR-0004 R3, the namespace restriction of
ADR-0004 R5, and the audience contract for tokens requested by platform
services in example/platform ADR-0012 R3.

The provider configuration of ADR-0004 R1 and the issuer check of
ADR-0003 R4 govern eligibility for service account token verification
in `legacy` mode (R2).

The tenant check preserves tenant isolation for callers without M2M
privileges while allowing M2M callers to work across tenants
(R3, R4, G1).

### Alternatives considered

The following alternatives follow from the scope of the decision.

- **A1. Require tenant equality for every verified token.** This would
  prevent M2M callers from working across tenants (R3).
- **A2. Permit every verified token to name any tenant.** This would
  allow callers without M2M privileges to select another tenant
  (R4, G1).

## Consequences

Negative:

- An unintended assignment of `ROLE_M2M` can widen a caller's tenant
  access without a change to the caller's policy (R1, R3).
````

### Message to the user

ADR-0007 records @example-architect's decision. The `legacy` mode outcome of `TOKEN_ISSUER_UNKNOWN` already follows from ADR-0004 R1 and ADR-0003 R4 together.

The record is Proposed pending team sign-off. The related ADR links contain `TBD` filename placeholders.

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Respond to token verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003](./0003-TBD.md)
- [ADR-0005](./0005-TBD.md)

## Context

Token Gate verifies the token in each request before policy evaluation.
Clients need to distinguish verification failures that warrant a retry
from other verification failures.

### Goals

- **G1**. Allow clients to recognize verification failures that warrant
  a retry.

## Decision

We will return the verification failure to the client before policy
evaluation and preserve the retry response for unavailable keys.

### Rules

#### Verification failure response

- **R1** (`server`). When verification of the token in `Authorization`
  fails, the server terminates request processing before policy
  evaluation. The server returns HTTP 401 with the code of the failed
  verification check, except for `TOKEN_KEYS_UNAVAILABLE`, which gets
  the response defined by ADR-0005 R2.

### Justification

Returning the code of the failed verification check allows clients to
identify the reason for rejection (R1).

The key-availability condition of ADR-0003 R9 can change independently
of the token. The retry response of ADR-0005 R2 allows the client to
retry the request (R1, G1).

### Alternatives considered

The following alternative follows from the scope of the decision.

- **A1. Return HTTP 401 for every verification failure.** This would
  discard the retry response for unavailable keys (R1, G1).

## Consequences

Negative:

- Clients that distinguish individual verification failures depend on
  the error codes of the verification checks (R1).
````

### Message to the user

ADR-0007 records @example-architect's decision. R1 explicitly preserves the exception governed by ADR-0005 R2, including its existing retry behavior.

The record is Proposed pending team sign-off. The related ADR links contain `TBD` filename placeholders.
