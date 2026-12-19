## Request 1

### File: docs/adr/0007-m2m-token-tenant-access.md

````markdown
# Use M2M token classification for tenant access

## Status

Proposed

### Participants and approvers

- Architect, `@example-architect`: decided the M2M classification and tenant access rules.

### Related ADRs

- [ADR-0003](https://github.com/example/token-gate/tree/HEAD/docs/adr/)
- [ADR-0004](https://github.com/example/token-gate/tree/HEAD/docs/adr/)
- [example/platform ADR-0012](https://github.com/example/platform/tree/HEAD/docs/adr/)

## Context

Token-gate checks the token in `Authorization` before policy evaluation. A request names a tenant, and a token can
carry a `tenant-id` claim.

A realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for
a service account.

## Decision

We will classify realm tokens and service account tokens as M2M tokens according to their type and claims. We will use
that classification to determine which tenants a caller may name.

### Terms

- **M2M token**: a token in `Authorization` classified as M2M under R1.
- **Non-M2M token**: a token in `Authorization` that is not classified as M2M under R1.

### Rules

#### Classification

- **R1** (`verify`). Token-gate classifies a verified token in `Authorization` as M2M if it is a realm token whose
  `realm_access.roles` contains `ROLE_M2M`, or if it is a service account token. Token-gate classifies every other
  verified token in `Authorization` as non-M2M.

#### Tenant access

- **R2** (`server`). For a request with a verified M2M token in `Authorization`, token-gate permits the request to name
  any tenant for tenant access checking.
- **R3** (`server`). For a request with a verified non-M2M token in `Authorization` that names a tenant other than the
  token's `tenant-id`, token-gate returns HTTP 403 with `CALLER_TENANT_MISMATCH`.
- **R4** (`server`). A request with a non-M2M token in `Authorization` does not reach a tenant other than the tenant
  named by the token's `tenant-id` claim.

### Justification

The architect's safety rationale for treating service account tokens as M2M relies on the service account subject
check in ADR-0004 R3, the namespace restriction in ADR-0004 R5, and the audience of tokens requested by platform
services in example/platform ADR-0012 R3 (R1, R2). The platform rule covers tokens that platform services request; the
notes do not establish that token-gate enforces that audience for every service account token it accepts.

The provider configuration in ADR-0004 R1 and the unknown issuer response in ADR-0003 R4 govern service account tokens
in `legacy` mode. Classification does not replace those checks.

### Alternatives considered

The meeting notes do not record alternatives.

## Consequences

Negative:

- Cross-tenant access for service account tokens depends on the trust assumptions behind their verification and
  issuance (R1, R2).

## Open points

- **O1.** For a verified non-M2M token with a missing or invalid `tenant-id` claim, should token-gate return
  `CALLER_TENANT_MISMATCH`, return another error, or apply an existing check? The architect decides. This affects
  R3 and R4.
- **O2.** Does token-gate verify the `netcracker` audience for every service account token it accepts, or is the
  rationale limited to tokens requested by platform services? The architect decides whether the scope of R1 and R2
  needs to change.
````

### Message to the user

The record is proposed. The missing or invalid `tenant-id` behavior and the audience assumption remain open before acceptance.

Who should own the ADR and who, in addition to the architect, must approve it? The exact filenames of the related records were not supplied, so the links point to their ADR directories.

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Participants and approvers

- Architect, `@example-architect`: decided the response to token verification failures.

### Related ADRs

- [ADR-0005](https://github.com/example/token-gate/tree/HEAD/docs/adr/)

## Context

Token-gate checks the token in `Authorization` before policy evaluation. Clients need a response that identifies a
failed verification check.

### Goals

- **G1**. Let clients retry when verification keys are unavailable.

## Decision

We will return a verification failure before policy evaluation, using the failed check's code. Key unavailability
uses the response specified by ADR-0005 R2.

### Rules

#### Verification failure responses

- **R1** (`server`). When verification of a token in `Authorization` fails with a code other than
  `TOKEN_KEYS_UNAVAILABLE`, token-gate returns HTTP 401 with the failed check's code before policy evaluation.
- **R2** (`server`). When verification of a token in `Authorization` fails with `TOKEN_KEYS_UNAVAILABLE`, token-gate
  returns the response specified by ADR-0005 R2 before policy evaluation.

### Justification

Returning the failed check's code identifies the verification failure (R1). The key-unavailability response gives
clients a retry signal (R2, G1).

### Alternatives considered

The meeting notes do not record alternatives.

## Consequences

Negative:

- Clients must handle the key-unavailability response separately from other verification failures (R1, R2).
````

### Message to the user

The record is proposed. Who should own it, and who, in addition to the architect, must approve it? The exact filename of ADR-0005 was not supplied, so its link points to the ADR directory.
