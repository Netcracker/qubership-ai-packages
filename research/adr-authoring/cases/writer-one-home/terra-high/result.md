## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Classify M2M tokens and restrict tenant access

## Status

Proposed

### Related ADRs

- [ADR-0004](<ADR-0004 file path>)
- [example/platform ADR-0012](<example/platform ADR-0012 URL>)

## Context

The service verifies tokens in `Authorization` before policy evaluation. Realm tokens are signed by Keycloak for a
realm. Service account tokens are signed by the Kubernetes API server for a service account.

## Decision

We will classify realm tokens and service account tokens as M2M tokens according to their claims and issuer type. We
will use that classification to restrict which tenant a token may name.

### Terms

- **M2M token**: a token in `Authorization` classified by R1.
- **Requested tenant**: the tenant named by the request.

### Rules

#### Token classification

- **R1** (`verify`). The service classifies a verified realm token in `Authorization` as an M2M token if and only if
  its `realm_access.roles` claim contains `ROLE_M2M`. The service classifies a verified service account token in
  `Authorization` as an M2M token.

#### Tenant access

- **R2** (`verify`). The tenant check permits a request with a verified M2M token in `Authorization` to name any
  requested tenant.
- **R3** (`verify`). When a request with a verified token in `Authorization` that is not an M2M token names a
  requested tenant other than the token's `tenant-id`, the service returns HTTP 403 with
  `CALLER_TENANT_MISMATCH`.
- **R4** (`verify`). A request with a token in `Authorization` that is not an M2M token never reaches a tenant other
  than the token's `tenant-id`.

### Justification

The service account classification (R1) relies on the subject and namespace restrictions in ADR-0004 R3 and
ADR-0004 R5, and on the audience requirement in example/platform ADR-0012 R3. M2M tokens can name a different tenant
(R2), while other tokens remain confined to their own tenant (R3, R4).

### Alternatives considered

- **A1. Allow every verified token to name any tenant.** R3 and R4 reject cross-tenant access for tokens that are not
  M2M tokens.

## Consequences

Negative:

- A credential classified as an M2M token can name any tenant (R2), so its classification and the restrictions on
  service account tokens are security-sensitive.

## Open points

- **O1.** If a verified token that is not an M2M token has a missing or unusable `tenant-id`, should the service
  return `CALLER_TENANT_MISMATCH`, or a different error? @example-architect decides. This affects R3 and R4.
- **O2.** Can a verified token in `Authorization` be neither a realm token nor a service account token? If so, should
  the service classify it as non-M2M or reject it? @example-architect decides. This affects R1, R3, and R4.
````

### Message to the user

The record is proposed pending the two open points. Please provide the paths for ADR-0004 and example/platform ADR-0012 so their links can be completed.

In `legacy` mode, the existing provider and unknown-issuer rules govern service account tokens: ADR-0004 R1 and ADR-0003 R4 remain unchanged.

## Request 2

### File: docs/adr/0007-verification-failure-responses.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](<ADR-0005 file path>)

## Context

The service verifies the token in `Authorization` before policy evaluation. A verification failure can result from
unavailable provider keys.

## Decision

We will return a verification failure to the client before policy evaluation, using the failed check's code and the
response appropriate to the failure.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails with a code other than
  `TOKEN_KEYS_UNAVAILABLE`, the service returns HTTP 401 with the code of the failed check before policy evaluation.
- **R2** (`server`). When verification of a token in `Authorization` fails with `TOKEN_KEYS_UNAVAILABLE`, the service
  returns the response specified by ADR-0005 R2 before policy evaluation.

### Justification

Returning verification failures before policy evaluation (R1, R2) prevents policy evaluation from using a token that
failed verification. The exception for unavailable keys (R2) gives the client the retry response of ADR-0005 R2.

### Alternatives considered

- **A1. Return HTTP 401 for unavailable keys.** R2 selects the retry response instead.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures (R1, R2).
````

### Message to the user

The record is proposed. Please provide the path for ADR-0005 so its link can be completed. ADR-0005 remains unchanged.
