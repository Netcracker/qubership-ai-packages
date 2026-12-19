## Request 1

### File: docs/adr/0007-classify-m2m-tokens-for-tenant-access.md

````markdown
# Classify M2M tokens for tenant access

## Status

Proposed

### Related ADRs

- ADR-0003 and ADR-0004 are listed in the [ADR reading guide](README.md).
- [example/platform](https://github.com/example/platform): ADR-0012.

## Context

Token Gate checks the token in `Authorization` before policy evaluation. Requests name a tenant, and realm tokens
can carry a `tenant-id` claim.

## Decision

We will classify realm tokens and service account tokens as M2M tokens according to their claims and token type.
We will use that classification to determine whether the caller is restricted to its own tenant.

### Terms

- **Realm token**: a token signed by Keycloak for a realm.
- **Service account token**: a token signed by the Kubernetes API server for a service account.
- **M2M token**: a token in `Authorization` classified by R1 or R2.

### Rules

#### M2M classification

- **R1** (`verify`). The service classifies a realm token in `Authorization` as an M2M token if and only if
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The service classifies a service account token in `Authorization` as an M2M token.

#### Tenant access

- **R3** (`verify`, `server`). The tenant check permits a request with a verified M2M token in `Authorization`
  to name any tenant.
- **R4** (`verify`, `server`). For a request with a verified token in `Authorization` that is not an M2M token,
  the service permits access only to the tenant named by the token's `tenant-id` claim. For any other tenant,
  the service returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The role identifies realm tokens intended for M2M use (R1). The meeting treated service account tokens as M2M
tokens (R2), relying on the subject and namespace checks of ADR-0004 R3 and R5 and the audience of tokens
requested by platform services in example/platform ADR-0012 R3. The tenant restriction distinguishes M2M callers
from other callers (R3, R4).

ADR-0004 R1 and ADR-0003 R4 govern issuer handling in `legacy` mode. Classification as an M2M token does not
replace verification.

### Alternatives considered

- **A1. Apply the caller's `tenant-id` restriction to every token.** R3 excludes this option for verified M2M
  tokens.

## Consequences

Negative:

- A verified service account token can pass the tenant check for any tenant (R2, R3). The safety of that
  classification depends on the scope and enforcement of the protections identified in the justification.

## Open points

- **O1.** @example-architect: Is the service account classification safe for every service account token the
  service can verify, or should it be limited further? ADR-0012 R3 covers tokens requested by platform services;
  the supplied rules do not establish that Token Gate checks `netcracker` as an audience. This affects R2 and R3.
- **O2.** @example-architect: If a non-M2M token has a missing or invalid `tenant-id` claim, should the service
  return `CALLER_TENANT_MISMATCH` or a different error? R4 assumes the token has a tenant that can be compared.
- **O3.** @example-architect: Are realm tokens and service account tokens the only token types to classify, or
  can another token type be an M2M token? This affects R1 through R4.
````

### Message to the user

The record is proposed. O1–O3 need decisions before acceptance. In particular, the platform audience rule covers tokens requested by platform services; it does not establish that Token Gate verifies that audience.

What response should a missing or invalid `tenant-id` receive, and can any token type beyond the two named types be an M2M token? Should the service account classification be limited further?

The exact filenames of the existing ADRs were not supplied, so the record links to the local reading guide. The accepted records remain unchanged.

## Request 2

### File: docs/adr/0007-return-verification-errors-before-policy-evaluation.md

````markdown
# Return token verification errors before policy evaluation

## Status

Proposed

### Related ADRs

- ADR-0005 is listed in the [ADR reading guide](README.md).

## Context

Token Gate checks the token in `Authorization` before policy evaluation. A client may retry when verification
cannot obtain keys.

## Decision

We will return the failed verification check's code before policy evaluation, using the existing response for
unavailable keys.

### Rules

#### Verification failures

- **R1** (`verify`, `server`). When a token in `Authorization` fails verification with a code other than
  `TOKEN_KEYS_UNAVAILABLE`, the service returns HTTP 401 with the failed check's code before policy evaluation.
  When the code is `TOKEN_KEYS_UNAVAILABLE`, the response is governed by ADR-0005 R2.

### Justification

Returning the failed check's code identifies the verification failure (R1). The exception preserves the retry
response for unavailable keys in ADR-0005 R2.

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** R1 excludes this response for
  `TOKEN_KEYS_UNAVAILABLE`, so clients can use the retry response of ADR-0005 R2.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures (R1).
````

### Message to the user

The record is proposed. It preserves ADR-0005 R2 as the exception for unavailable keys. The exact filename of ADR-0005 was not supplied, so the record links to the reading guide. The accepted record remains unchanged.
