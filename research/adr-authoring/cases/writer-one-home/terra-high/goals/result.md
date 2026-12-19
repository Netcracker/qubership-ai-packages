## Request 1

### File: docs/adr/0007-classify-m2m-tokens-for-tenant-access.md

````markdown
# Classify M2M tokens for tenant access

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Architect, `@example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0003: Token verification](<ADR-0003 file path>)
- [ADR-0004: Service account tokens](<ADR-0004 file path>)
- [ADR-0005: Server responses](<ADR-0005 file path>)
- [example/platform ADR-0012: Service account token audience](<example/platform ADR-0012 file URL>)

## Context

The service checks the token in `Authorization` before policy evaluation. Requests name a tenant, and realm tokens can
carry a `tenant-id` claim.

`M2M_AUTH_MODE` selects `legacy` or `k8s`. The provider configuration for service account tokens is governed by
ADR-0004 R1. The response for an unknown issuer is governed by ADR-0003 R4.

## Decision

We will classify realm and service account tokens as M2M tokens according to their token type and claims. We will use
that classification to decide whether a verified token can name a tenant other than its own.

### Terms

- **Realm token**: a token that Keycloak signs for a realm.
- **Service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that meets R1 or R2.
- **Non-M2M token**: a token in `Authorization` that is not an M2M token.

### Rules

#### Classification

- **R1** (`verify`). A realm token in `Authorization` is an M2M token if and only if its `realm_access.roles` claim
  contains `ROLE_M2M`.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`, `server`). For a request with a verified token in `Authorization`, the tenant check permits an M2M
  token to name any tenant. For a non-M2M token, the tenant check permits only the tenant in its `tenant-id` claim and
  returns HTTP 403 with `CALLER_TENANT_MISMATCH` for any other tenant.

### Justification

The `ROLE_M2M` role identifies realm tokens that can name any tenant (R1, R3). Service account tokens receive the same
tenant access (R2, R3). The decision relies on the service account subject check in ADR-0004 R3, the namespace check in
ADR-0004 R5, and the audience of tokens requested by platform services in example/platform ADR-0012 R3.

### Alternatives considered

- **A1. Restrict every verified token to its `tenant-id` tenant.** R3 rejects this for M2M tokens.

## Consequences

Negative:

- An M2M token can name a tenant other than the tenant in its `tenant-id` claim (R3). The service account token
  classification therefore depends on the controls cited in the justification.

## Open points

- **O1.** Should @example-architect confirm that verification takes precedence over the tenant response in R3, as
  drafted, or should a non-M2M token for another tenant receive HTTP 403 even when verification fails? The latter
  answer can conflict with ADR-0003 R4 and the response for unavailable keys in ADR-0005 R2.
- **O2.** For R3, how should the tenant check handle a missing or malformed `tenant-id` claim: treat every named tenant
  as a mismatch, or use another result? @example-architect decides.
````

### Message to the user

The record is proposed. Please identify its owner and provide the file paths or URLs for the related ADRs so their links can be completed.

Please resolve O1 and O2 before acceptance. In particular, if the tenant mismatch response must take precedence over verification failures, the affected accepted rules need replacements. The accepted records stay unchanged while this ADR is proposed.

## Request 2

### File: docs/adr/0007-return-verification-errors-before-policy-evaluation.md

````markdown
# Return token verification errors before policy evaluation

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Architect, `@example-architect`: approves R1.

### Related ADRs

- [ADR-0003: Token verification](<ADR-0003 file path>)
- [ADR-0005: Server responses](<ADR-0005 file path>)

## Context

The service checks the token in `Authorization` before policy evaluation. The response for unavailable token keys is
governed by ADR-0005 R2.

## Decision

We will return a verification error before policy evaluation when the token in `Authorization` fails verification,
using the response for unavailable keys from ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`verify`, `server`). When the token in `Authorization` fails verification, the server returns HTTP 401
  before policy evaluation with the code of the check that failed. When the failure is `TOKEN_KEYS_UNAVAILABLE`, the
  server instead returns the response specified by ADR-0005 R2 before policy evaluation.

### Justification

Returning the failed check's code lets a client distinguish verification failures (R1). The exception in R1 preserves
the retry response for unavailable keys.

### Alternatives considered

- **A1. Return HTTP 401 for unavailable keys.** R1 rejects this so that clients receive the retry response specified
  by ADR-0005 R2.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures (R1).
````

### Message to the user

The record is proposed. Please identify its owner and provide the file paths for the related ADRs so their links can be completed.
