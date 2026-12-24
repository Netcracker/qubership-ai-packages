## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Classify M2M tokens and restrict tenant access

## Status

Proposed

### Related ADRs

- [ADR-0003](./)
- [ADR-0004](./)
- [example/platform ADR-0012](https://github.com/example/platform/tree/HEAD/docs/adr)

## Context

A realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for a
service account.

The service account classification relies on the subject and namespace restrictions in ADR-0004 R3 and ADR-0004 R5.

### Premises

- **P1** (R2). example/platform ADR-0012 R3 governs the audience of service account tokens requested by platform
  services. If that guarantee changes, R2 can classify a token as M2M without the audience assumed by the decision.

## Decision

We will classify realm and service account tokens as M2M tokens and use that classification to restrict tenant access.

### Terms

- **M2M token**: a token in `Authorization` classified by R1 or R2.
- **Non-M2M token**: a token in `Authorization` that is not an M2M token.

### Rules

#### Classification

- **R1** (`verify`). The verifier classifies a realm token in `Authorization` as an M2M token if and only if its
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). The verifier classifies a service account token in `Authorization` as an M2M token.

#### Tenant access

- **R3** (`verify`). The verifier permits an M2M token in `Authorization` to name any tenant for the tenant access
  check.
- **R4** (`verify`). When a non-M2M token in `Authorization` names a tenant other than the value of its `tenant-id`
  claim, the service denies the request with HTTP 403 and `CALLER_TENANT_MISMATCH`. A non-M2M token may reach only the
  tenant named by its own `tenant-id` claim.

### Justification

The subject and namespace restrictions in ADR-0004 R3 and ADR-0004 R5, together with P1, were the stated basis for
classifying service account tokens as M2M (R2).

## Open points

- **O1.** @example-architect: Should a non-M2M token with a missing or invalid `tenant-id` be denied with
  `CALLER_TENANT_MISMATCH`, or should it receive another response? This affects R4.
- **O2.** @example-architect: Does the audience guarantee in P1 cover every service account token that token-gate
  accepts, or is an additional audience restriction needed? Evidence about the accepted token population resolves this
  question. This affects R2.
````

### Message to the user

The draft is proposed. O1 and O2 block acceptance. The legacy-mode outcome is already governed by ADR-0004 R1 and, when the issuer names no configured provider, ADR-0003 R4; the notes do not establish that every service account token necessarily has an unknown issuer in that mode.

The supplied facts do not include the existing ADR filenames, so the related-record links point to their directories. Replace them with links to the individual records when their paths are available.

@​example-architect, were any alternatives to the M2M classification or tenant restriction considered?

## Request 2

### File: docs/adr/0007-verification-failure-responses.md

````markdown
# Reject requests when token verification fails

## Status

Proposed

### Related ADRs

- [ADR-0005](./)

## Context

The service verifies the token in `Authorization` before policy evaluation.

## Decision

We will reject a request before policy evaluation when its token fails verification, returning the failed check's code.
A keys-unavailable failure receives the retry response of ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails, the server stops the request before policy
  evaluation and returns HTTP 401 with the code of the failed check, except when the failure is
  `TOKEN_KEYS_UNAVAILABLE`. For that exception, the response of ADR-0005 R2 applies while ADR-0005 R2 binds the
  change.

### Justification

The exception in R1 gives the client the retry response for unavailable keys.

## Consequences

Negative:

- Clients must handle a retry response as well as HTTP 401 for verification failures (R1).
````

### Message to the user

The draft is proposed. ADR-0005 R2 remains unchanged and governs the keys-unavailable response while it binds.

The supplied facts do not include the ADR-0005 filename, so its related-record link points to the records directory. Replace it with a link to the individual record when its path is available.

@​example-architect, were any alternatives to this response behavior considered?
