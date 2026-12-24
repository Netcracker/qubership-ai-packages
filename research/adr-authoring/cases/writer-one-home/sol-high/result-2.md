## Request 1

### File: docs/adr/0007-m2m-tenant-access.md

````markdown
# Permit cross-tenant access for M2M tokens

## Status

Proposed

### Related ADRs

- [ADR-0003](<ADR-0003-relative-path>)
- [ADR-0004](<ADR-0004-relative-path>)
- [example/platform ADR-0012](<platform-ADR-0012-URL>)

## Context

Token-gate verifies tokens issued by Keycloak and the Kubernetes API server.
Services need to operate across tenant boundaries while other callers require
tenant isolation.

### Goals

- **G1**. Support services that operate across tenants.
- **G2**. Preserve tenant isolation for callers without M2M privileges.

## Decision

We will classify verified tokens as M2M according to their type and claims,
and use that classification to control access across tenant boundaries.

The architect, @example-architect, made this decision.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs for
  a service account.
- **M2M token**: a token that meets R1.
- **Requested tenant**: the tenant that the request names.

### Rules

#### M2M classification

- **R1** (`verify`). The verifier classifies a token in `Authorization` as an
  M2M token if and only if the token passes verification and meets either of
  the following conditions.

  - The token is a realm token whose `realm_access.roles` contains `ROLE_M2M`.
  - The token is a service account token.

#### Tenant access

- **R2** (`verify`, `server`). For a request with a verified token in
  `Authorization`, the tenant check permits access to the requested tenant
  according to the token's classification.

  - For an M2M token, the tenant check permits any requested tenant.
  - For any other verified token, the tenant check permits only a requested
    tenant that matches its `tenant-id` claim. If the requested tenant has no
    matching claim, the server rejects the request with HTTP 403 and
    `CALLER_TENANT_MISMATCH`.

### Justification

Realm tokens carry the role that identifies M2M callers (R1). Classifying
verified service account tokens as M2M relies on the subject check in
ADR-0004 R3, the namespace check in ADR-0004 R5, and the audience contract for
tokens requested by platform services in example/platform ADR-0012 R3.

In `legacy` mode, verification before M2M classification (R1) relies on the
provider configuration in ADR-0004 R1 and unknown-issuer handling in
ADR-0003 R4.

The tenant check lets M2M callers operate across tenants (G1) and confines
other callers to their own tenant (G2).

### Alternatives considered

- **A1. Require a matching `tenant-id` claim for every verified token.**
  R2 excludes this design because it would prevent M2M callers from
  operating across tenants (G1).

## Consequences

Negative:

- A compromised M2M credential can pass the tenant check for every
  requested tenant (R2). The decision accepts this risk to support
  cross-tenant service operations (G1).
````

### Message to the user

ADR-0007 records the M2M classification and tenant access decision.

The `TOKEN_ISSUER_UNKNOWN` outcome for service account tokens in `legacy` mode already follows from ADR-0004 R1 and ADR-0003 R4.

The record is `Proposed` pending team sign-off. The related ADR link destinations need the actual filenames and platform record URL.

## Request 2

### File: docs/adr/0007-verification-failure-responses.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](<ADR-0005-relative-path>)

## Context

Token verification can fail because of the supplied token or the
unavailability of verification keys. Clients need to distinguish failures
for which a retry may succeed.

### Goals

- **G1**. Prevent policy evaluation of requests whose tokens fail verification.
- **G2**. Allow clients to retry when verification keys are unavailable.

## Decision

We will terminate requests that fail token verification before policy
evaluation and return a response based on the verification failure code.

The architect, @example-architect, made this decision.

### Rules

#### Verification failure responses

- **R1** (`server`). When verification of a token in `Authorization` fails,
  the server terminates the request before policy evaluation. The server
  determines the response from the verification failure code.

  - For `TOKEN_KEYS_UNAVAILABLE`, the server returns the response specified
    by ADR-0005 R2.
  - For every other verification failure code, the server returns HTTP 401
    with the code of the check that failed.

### Justification

Terminating the request on verification failure ensures that policy
evaluation receives requests whose tokens have passed verification (R1, G1).

The response for unavailable keys follows the retry contract in ADR-0005 R2,
so clients can retry a request once keys become available (G2).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** R1 excludes this
  design to preserve the retry contract in ADR-0005 R2 (G2).

## Consequences

Negative:

- Verification failure codes form part of the HTTP response contract (R1).
  Changing a code may require changes in clients that consume it.
````

### Message to the user

ADR-0007 records the general verification failure response and explicitly gives precedence to ADR-0005 R2 for unavailable keys. The existing issuer and subject verification rules are consistent with this decision.

The record is `Proposed` pending team sign-off. The link to ADR-0005 needs its actual filename.
