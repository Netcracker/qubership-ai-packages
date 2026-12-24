## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Classify M2M tokens and restrict tenant access

## Status

Proposed

### Related ADRs

- [ADR-0004](<ADR-0004-file>)
- [example/platform ADR-0012](<example-platform-ADR-0012-file>)

## Context

A realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for a
service account.

### Premises

- **P1** (R2, R3). The service account tokens accepted by this service carry the audience `netcracker`. The audience
  requirement of example/platform ADR-0012 R3 covers tokens requested by platform services. If accepted tokens outside
  that scope lack the audience, R2 and R3 can permit them to name any tenant.

## Decision

We will classify verified tokens as M2M tokens by their type and claims. We will permit M2M tokens to name any tenant
and restrict other tokens to their own tenant.

### Terms

- **M2M token**: a token classified as M2M under R1 or R2.
- **Own tenant**: the tenant named by a token's `tenant-id` claim.

### Rules

#### Token classification

- **R1** (`verify`). The service classifies a verified realm token in `Authorization` as an M2M token if and only if
  its `realm_access.roles` claim contains `ROLE_M2M`.
- **R2** (`verify`). The service classifies a verified service account token in `Authorization` as an M2M token.

#### Tenant access

- **R3** (`verify`). The service permits an M2M token in `Authorization` to name any tenant for the tenant check.
- **R4** (`verify`). When a verified token in `Authorization` is not an M2M token and the requested tenant differs
  from its own tenant, the service returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The service account classification relies on the subject and namespace restrictions of ADR-0004 R3 and ADR-0004 R5,
and on P1 (R2, R3).

## Open points

- **O1.** Can @example-architect confirm P1 for every service account token this service accepts, including tokens
  outside the scope of example/platform ADR-0012 R3? Evidence must identify the token sources and show that accepted
  tokens carry `netcracker`, or establish an enforceable contract that does so. P1 affects R2 and R3.
- **O2.** For a verified non-M2M token with a missing or invalid `tenant-id`, should the service return HTTP 403 with
  `CALLER_TENANT_MISMATCH`, or use another response? @example-architect decides; the answer affects R4.
- **O3.** Should verified tokens that are neither realm tokens nor service account tokens be classified as non-M2M,
  or is another classification intended? @example-architect decides; the answer affects R4.
````

### Message to the user

ADR-0007 is proposed. P1 and the tenant and classification questions must be resolved before acceptance.

The legacy-mode issuer outcome is already governed by ADR-0003 R4 and the provider configuration by ADR-0004 R1, so I did not repeat them as new rules. The accepted records remain unchanged.

What are the actual filenames for ADR-0004 and example/platform ADR-0012? Replace the link placeholders with those paths.

## Request 2

### File: docs/adr/0007-token-verification-failures.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](<ADR-0005-file>)

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will return a verification failure before policy evaluation, using the failed check's code and the response required
for the failure.

### Rules

#### Verification failures

- **R1** (`verify`, `server`). When a token in `Authorization` fails verification, the service returns the failed
  check's code before policy evaluation. The service returns HTTP 401, except for `TOKEN_KEYS_UNAVAILABLE`, whose
  response is governed by ADR-0005 R2.

### Justification

The exception for `TOKEN_KEYS_UNAVAILABLE` preserves the retry response of ADR-0005 R2.
````

### Message to the user

ADR-0007 is proposed. The existing retry response remains governed by ADR-0005 R2; the accepted record stays unchanged.

What is the actual filename for ADR-0005? Replace the link placeholder with that path.
