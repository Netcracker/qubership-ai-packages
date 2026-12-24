## Request 1

### File: docs/adr/0007-classify-m2m-tokens-and-restrict-tenant-access.md

````markdown
# Classify M2M tokens and restrict tenant access

## Status

Proposed

### Related ADRs

- [ADR-0003](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+ADR-0003&type=code)
- [ADR-0004](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+ADR-0004&type=code)
- [example/platform ADR-0012](https://github.com/search?q=repo%3Aexample%2Fplatform+ADR-0012&type=code)

## Context

Token verification precedes policy evaluation. Realm tokens are signed by Keycloak for a realm; service account tokens
are signed by the Kubernetes API server for a service account.

### Premises

- **P1** (R2, R3). example/platform ADR-0012 R3 specifies the audience of service account tokens requested by platform
  services. If that guarantee changes, the basis for treating those tokens as M2M may no longer hold, while R2 and R3
  would still allow them to name any tenant.

## Decision

We will classify verified realm and service account tokens as M2M according to their type and claims. We will use that
classification to restrict which tenant a token may name.

### Terms

- **M2M token**: a verified token classified as M2M under R1 or R2.

### Rules

#### Classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as M2M if and only if its
  `realm_access.roles` claim contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies a verified service account token in `Authorization` as M2M.

#### Tenant access

- **R3** (`verify`). For a request with an M2M token in `Authorization`, the tenant check permits any named tenant.
- **R4** (`verify`, `server`). For a request with a verified token in `Authorization` that is not M2M, the tenant
  check permits only the tenant named by its `tenant-id` claim. For any other tenant, the server returns HTTP 403 with
  `CALLER_TENANT_MISMATCH`.

### Justification

The classification of service account tokens relies on the subject and namespace restrictions in ADR-0004 R3 and
ADR-0004 R5, and on the audience specified by example/platform ADR-0012 R3 (R2, P1). The platform rule covers tokens
requested by platform services; the notes do not establish that it covers every service account token the verifier
accepts.

## Open points

- **O1.** Does @example-architect intend R2 and R3 to cover service account tokens outside the scope of
  example/platform ADR-0012 R3? If so, what evidence establishes that granting those tokens access to name any tenant
  is safe?
- **O2.** For R4, should a missing, malformed, or otherwise unusable `tenant-id` produce HTTP 403 with
  `CALLER_TENANT_MISMATCH`, or another response? @example-architect decides.
- **O3.** Can the providers file contain token types other than realm and service account tokens? If so, should R4 treat
  them as non-M2M, or can they be classified as M2M by another criterion? @example-architect decides.
````

### Message to the user

ADR-0007 is proposed. Its open points need decisions before acceptance. The existing records remain unchanged; the legacy-mode issuer outcome is already governed by ADR-0003 R4 and ADR-0004 R1, so it is not repeated as a new rule.

The existing ADR filenames and the platform record’s path were not supplied. The related-record links use repository searches and should be replaced with direct links when those paths are available.

## Request 2

### File: docs/adr/0007-return-verification-errors-before-policy-evaluation.md

````markdown
# Return token verification errors before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](https://github.com/search?q=repo%3Aexample%2Ftoken-gate+ADR-0005&type=code)

## Context

The service verifies a token in `Authorization` before policy evaluation. A temporary lack of keys needs a retryable
response.

## Decision

We will return a verification failure before policy evaluation, using the failed check's code and the response
appropriate to the failure.

### Rules

#### Verification failures

- **R1** (`verify`, `server`). When verification of a token in `Authorization` fails, the server returns HTTP 401 with
  the failed check's code before policy evaluation. For `TOKEN_KEYS_UNAVAILABLE`, the response instead follows
  ADR-0005 R2 while that rule binds the change.

### Justification

The exception for `TOKEN_KEYS_UNAVAILABLE` preserves the retry response of ADR-0005 R2 (R1).
````

### Message to the user

ADR-0007 is proposed. The existing ADR-0005 remains unchanged; its response for `TOKEN_KEYS_UNAVAILABLE` takes precedence while ADR-0005 R2 binds the change.

The filename of ADR-0005 was not supplied. Its related-record link uses a repository search and should be replaced with a direct link when the path is available.
