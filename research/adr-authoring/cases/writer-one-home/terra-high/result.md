## Request 1

### File: docs/adr/0007-classify-m2m-tokens-for-tenant-access.md

````markdown
# Classify M2M tokens for tenant access

## Status

Proposed

### Related ADRs

- [ADR-0004 in the reading guide](README.md)
- [example/platform ADR-0012](https://github.com/example/platform)

## Context

A realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for a
service account.

### Premises

- **P1** (R2). The security rationale for treating a service account token as an M2M token relies on the audience
  guarantee of example/platform ADR-0012 R3. That guarantee covers tokens requested by platform services. If tokens
  outside that scope can reach token-gate, or the guarantee changes, R2 could classify a token as M2M without the
  audience on which the rationale relies.

## Decision

We will classify tokens in `Authorization` as M2M tokens and use that classification to constrain tenant access.

### Terms

- **M2M token**: a token in `Authorization` classified by R1 or R2.
- **Non-M2M token**: a token in `Authorization` that is not an M2M token.

### Rules

#### Classification

- **R1** (`verify`). The verifier classifies a realm token in `Authorization` as an M2M token if and only if its
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies a service account token in `Authorization` as an M2M token.

#### Tenant access

- **R3** (`verify`). The tenant restriction permits an M2M token in `Authorization` to name any tenant.
- **R4** (`verify`). When a non-M2M token in `Authorization` names a tenant other than the tenant in its `tenant-id`
  claim, token-gate returns HTTP 403 with `CALLER_TENANT_MISMATCH` and does not allow the request to reach that tenant.

### Justification

The decision relies on the service account subject and namespace checks of ADR-0004 R3 and ADR-0004 R5, and on P1,
to support the classification in R2.

## Open points

- **O1.** @example-architect: Can tokens outside the scope of example/platform ADR-0012 R3 reach token-gate, and does
  token-gate verify the intended audience? Resolve P1 with evidence from the deployed platform and verifier
  configuration; the answer affects the security rationale for R2 and R3.
- **O2.** @example-architect: When a non-M2M token has a missing or invalid `tenant-id` claim, should token-gate return
  `CALLER_TENANT_MISMATCH` or a different error? The answer affects R4.
````

### Message to the user

The record is proposed pending the audience and `tenant-id` questions in its open points.

The notes say a service account token in `legacy` mode gets `TOKEN_ISSUER_UNKNOWN`. ADR-0004 R1 establishes that the
mode has no service account token provider, while ADR-0003 R4 covers an issuer that names no provider. Do provider
issuer names guarantee that a service account token cannot name another provider in `legacy` mode? The answer is
needed to establish the stated outcome.

Which alternative approaches, if any, did the meeting consider?

## Request 2

### File: docs/adr/0007-respond-to-token-verification-failures.md

````markdown
# Respond to token verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005 in the reading guide](README.md)

## Context

Token verification precedes policy evaluation.

## Decision

We will respond to token verification failures before policy evaluation, using the failed check's code and the response
for unavailable keys established by ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails with a code other than
  `TOKEN_KEYS_UNAVAILABLE`, token-gate returns HTTP 401 with the failed check's code before policy evaluation.

### Justification

The response for unavailable keys follows ADR-0005 R2 so that the client retries.
````

### Message to the user

The record leaves `TOKEN_KEYS_UNAVAILABLE` to ADR-0005 R2, which already settles that response.

Which alternative approaches, if any, did the meeting consider?
