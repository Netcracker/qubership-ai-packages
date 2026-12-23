## Request 1

### File: docs/adr/0007-m2m-tenant-access.md

````markdown
# Use M2M token classification to control tenant access

## Status

Proposed

### Related ADRs

- [ADR-0003](<ADR-0003-file>)
- [ADR-0004](<ADR-0004-file>)
- [example/platform ADR-0012](https://github.com/example/platform)

## Context

Token-gate checks tokens before policy evaluation. Realm tokens are signed by Keycloak for a realm. Service account
tokens are signed by the Kubernetes API server for a service account.

## Decision

We will classify realm and service account tokens as M2M tokens by their token type and claims. We will use that
classification to determine which tenant a token may name.

### Terms

- **M2M token**: a token classified as M2M under R1 or R2.

### Rules

#### Classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as an M2M token if and only if
  its `realm_access.roles` claim contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies a verified service account token in `Authorization` as an M2M token.

#### Tenant access

- **R3** (`verify`). The tenant check permits a request with a verified M2M token in `Authorization` to name any
  tenant.
- **R4** (`verify`, `server`). For a request with a verified token in `Authorization` that is not an M2M token, the
  tenant check permits only the tenant named by its `tenant-id` claim. If the requested tenant does not match that
  claim, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.
- **R5** (`verify`, `server`). A request with a token in `Authorization` that is not an M2M token never reaches a
  tenant other than the tenant named by its `tenant-id` claim.

### Justification

The `ROLE_M2M` role identifies realm tokens intended for M2M access (R1). The architect's rationale for classifying
service account tokens as M2M relies on the subject and namespace checks in ADR-0004 R3 and ADR-0004 R5, and on the
platform token audience in example/platform ADR-0012 R3 (R2).

M2M callers can name a tenant without being limited to a claim on the token (R3). Other callers remain limited to
their own tenant (R4, R5).

In `legacy` mode, the provider configuration of ADR-0004 R1 and the unknown-issuer response of ADR-0003 R4 govern a
service account token whose issuer names no configured provider.

### Alternatives considered

- **A1. Limit every verified token to its `tenant-id` claim.** R3 rejects this restriction for M2M tokens.
- **A2. Let every verified token name any tenant.** R4 rejects this access for tokens that are not M2M tokens.

## Consequences

Negative:

- M2M classification permits a token to name tenants beyond its own `tenant-id` claim (R3). The classification
  therefore relies on the controls cited in the justification.

## Open points

- **O1.** Should a verified non-M2M token with a missing or unusable `tenant-id` receive
  `CALLER_TENANT_MISMATCH`, as R4 assumes, or a different response? @example-architect decides. This affects R4 and
  R5.
- **O2.** Does the service account token audience in example/platform ADR-0012 R3 provide sufficient assurance for
  every service account token that token-gate accepts, or is an additional audience constraint needed?
  @example-architect decides. This affects R2.
````

### Message to the user

ADR-0007 is proposed. The accepted records remain unchanged. The notes do not identify the filenames of ADR-0003 or ADR-0004, so their links need their actual filenames. The platform link points to the repository; it needs the ADR-0012 file path.

@​example-architect: Should a verified non-M2M token with a missing or unusable `tenant-id` get `CALLER_TENANT_MISMATCH`, or a different response? Does the platform audience requirement cover the service account tokens token-gate accepts sufficiently, or should token-gate enforce an additional audience constraint?

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](<ADR-0005-file>)

## Context

Token-gate checks the token in `Authorization` before policy evaluation. Clients need a response that distinguishes a
verification failure from a temporary lack of keys.

## Decision

We will return a verification failure before policy evaluation. We will preserve the retry response for unavailable
keys.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails, the server returns HTTP 401 with the code
  of the failed check before policy evaluation, except when the failure is `TOKEN_KEYS_UNAVAILABLE`. In that case,
  the server returns the response specified by ADR-0005 R2 before policy evaluation.

### Justification

Returning the failed check's code identifies the verification failure to the client (R1). The exception preserves the
retry response for unavailable keys (R1).

### Alternatives considered

- **A1. Return HTTP 401 for `TOKEN_KEYS_UNAVAILABLE`.** R1 rejects this response so that the client receives the retry
  response of ADR-0005 R2.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures (R1). This preserves
  the retry response for that condition.
````

### Message to the user

ADR-0007 is proposed. ADR-0005 remains unchanged. The notes do not identify its filename, so the link to it needs the actual filename.
