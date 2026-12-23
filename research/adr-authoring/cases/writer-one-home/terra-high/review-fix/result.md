## Request 1

### File: docs/adr/0007-m2m-token-tenant-access.md

````markdown
# Classify M2M tokens for tenant access

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decides R1 to R3.

### Related ADRs

- [ADR-0003](README.md)
- [ADR-0004](README.md)
- [example/platform ADR-0012](https://github.com/example/platform/tree/HEAD/docs/adr)

## Context

Token-gate checks the token in `Authorization` before policy evaluation. Requests name a tenant, and realm tokens
carry a `tenant-id` claim.

## Decision

We will classify realm tokens and service account tokens as M2M tokens according to their token type and claims.
We will use that classification to decide whether the caller's tenant limits a request.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` classified as M2M under R1.

### Rules

#### M2M classification

- **R1** (`verify`). For a verified token in `Authorization`, token-gate classifies the token as M2M if and only if
  it is a service account token or it is a realm token whose `realm_access.roles` holds `ROLE_M2M`.

#### Tenant access

- **R2** (`verify`). For a verified M2M token in `Authorization`, token-gate permits a request to name any tenant
  without rejecting it on the basis of the caller's tenant.
- **R3** (`verify`, `server`). For a verified token in `Authorization` that is not M2M, token-gate permits a request
  to reach only the tenant named by the token's `tenant-id` claim. When the request names a different tenant,
  token-gate returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The `ROLE_M2M` role identifies realm tokens intended for machine-to-machine access (R1). Service account tokens
also qualify (R1). The decision relies on the service account subject check in ADR-0004 R3, the namespace restriction
in ADR-0004 R5, and the audience requirement for tokens requested by platform services in example/platform
ADR-0012 R3.

M2M callers can name any tenant, while other callers remain confined to their own tenant (R2, R3). In `legacy`
mode, the provider configuration requirement of ADR-0004 R1 and the unknown issuer response of ADR-0003 R4 govern
service account tokens before this classification applies.

### Alternatives considered

- **A1. Limit every caller to the tenant in its `tenant-id` claim.** This would prevent M2M callers from naming
  other tenants (R2).

## Consequences

Negative:

- An accepted M2M token can name a tenant other than the tenant in its `tenant-id` claim. The service account
  classification therefore depends on the boundaries identified in the justification.

## Open points

- **O1.** How should token-gate identify the requested tenant and compare it with `tenant-id`, and what response
  should it return when either value is missing? `example-architect` decides. R3 is affected.
- **O2.** Does token-gate verify the intended audience for every service account token it accepts, including tokens
  outside the scope of example/platform ADR-0012 R3? `example-architect` decides whether that boundary is sufficient
  for R1 and R2.
````

### Message to the user

The record is proposed. Before acceptance, @example-architect needs to resolve O1 and O2. The platform audience rule covers tokens requested by platform services; it does not establish the audience of every service account token token-gate might receive.

The supplied repository facts do not include the existing ADR filenames or titles. The related-record links point to the reading guide or ADR directory and should be replaced with direct links once those filenames are available.

## Request 2

### File: docs/adr/0007-token-verification-failures.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decides R1.

### Related ADRs

- [ADR-0005](README.md)

## Context

Token-gate checks the token in `Authorization` before policy evaluation. Clients can retry when verification cannot
proceed because keys are unavailable.

## Decision

We will return verification failures before policy evaluation, using the failed check's code and the response
appropriate to the failure.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails, token-gate returns HTTP 401 with the
  code of the check that failed before policy evaluation, except for `TOKEN_KEYS_UNAVAILABLE`, which gets the
  response specified by ADR-0005 R2 before policy evaluation.

### Justification

Returning the failed check's code identifies the verification failure to the client (R1). The exception preserves
the retry response for unavailable keys (R1).

### Alternatives considered

- **A1. Return HTTP 401 for `TOKEN_KEYS_UNAVAILABLE`.** This would prevent the client from receiving the retry
  response chosen for unavailable keys (R1).

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures to retry that
  condition.
````

### Message to the user

The record is proposed. The supplied repository facts do not include the filename or title of ADR-0005, so its related-record link points to the reading guide. Replace it with a direct link when the filename is available.
