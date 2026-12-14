## Request 1

### File: docs/adr/0007-scope-tenant-access-by-token-type.md

````markdown
# Scope tenant access by token type

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decided R1 to R3.

### Related ADRs

- [ADR-0004](<ADR-0004 file path>)
- [example/platform ADR-0012](<example/platform ADR-0012 file URL>)

## Context

The service checks the token in `Authorization` before policy evaluation. Requests identify a tenant, and callers
need different tenant scopes depending on the token they use.

A realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for a
service account.

## Decision

We will classify verified tokens as M2M by their token type and claims. We will use that classification to scope
tenant access.

### Terms

- **M2M token**: a verified token in `Authorization` that meets R1.
- **Non-M2M token**: a verified token in `Authorization` that does not meet R1.

### Rules

#### Token classification

- **R1** (`verify`). The service classifies a verified token in `Authorization` as an M2M token if it is a realm
  token whose `realm_access.roles` contains `ROLE_M2M`, or if it is a service account token. The service classifies
  every other verified token in `Authorization` as a non-M2M token.

#### Tenant access

- **R2** (`verify`). The tenant check permits a request with an M2M token in `Authorization` to name any tenant.
- **R3** (`verify`, `server`). When a request with a non-M2M token in `Authorization` names a tenant other than the
  token's `tenant-id` claim, the service returns HTTP 403 with `CALLER_TENANT_MISMATCH` and does not let the request
  reach that tenant.

### Justification

The role distinguishes M2M realm tokens from other realm tokens (R1). The subject and namespace restrictions of
ADR-0004 R3 and R5, and the audience requirement of example/platform ADR-0012 R3, support treating service account
tokens as M2M tokens (R1). Tenant scoping lets M2M callers name a tenant while limiting other callers to their own
tenant (R2, R3).

### Alternatives considered

- **A1. Treat every realm token as M2M.** Rejected by R1: realm tokens without `ROLE_M2M` would gain the M2M tenant
  scope.
- **A2. Restrict every token to its `tenant-id` claim.** Rejected by R2: M2M callers could not name another tenant.

## Consequences

Negative:

- An M2M token can name a tenant other than its own, so a misclassified or compromised M2M token has a wider tenant
  scope (R1, R2).

## Open points

- **O1.** What happens when a non-M2M token has a missing or unusable `tenant-id` claim: does the service reject the
  token, or return `CALLER_TENANT_MISMATCH` for every requested tenant? `example-architect` decides; this affects R3.
- **O2.** Is the service account token audience checked against `netcracker` before R1 classifies the token, and are
  tokens outside the scope of example/platform ADR-0012 R3 accepted? `example-architect` decides; this affects the
  safety of R1.
````

### Message to the user

The record is proposed. The missing-tenant and audience questions remain open, so they block acceptance.

What should happen when a non-M2M token has a missing or unusable `tenant-id`? Is the `netcracker` audience checked before classification, and can the service accept service account tokens outside the scope of example/platform ADR-0012 R3? Who approves the record?

The meeting notes describe the legacy-mode issuer result already governed by ADR-0003 R4 and ADR-0004 R1, so the draft does not repeat it. The accepted records stay unchanged. Replace the ADR link placeholders with the actual file paths or URLs.

## Request 2

### File: docs/adr/0007-return-verification-failures-before-policy-evaluation.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decided R1 and R2.

### Related ADRs

- [ADR-0005](<ADR-0005 file path>)

## Context

The service verifies the token in `Authorization` before policy evaluation. Clients need a response that identifies a
verification failure and distinguishes a failure caused by unavailable keys.

## Decision

We will return verification failures before policy evaluation. We will use the response for unavailable keys defined
by ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`server`). When a token in `Authorization` fails verification, the service returns HTTP 401 with the code
  of the check that failed, except that `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2.
- **R2** (`server`). When a token in `Authorization` fails verification, the service returns the failure response
  before policy evaluation.

### Justification

Returning the failed check's code identifies the verification failure to the client (R1). The response for unavailable
keys gives the client a retry signal (R1). Returning the failure before policy evaluation prevents policy evaluation
from processing a request whose token failed verification (R2).

### Alternatives considered

- **A1. Return HTTP 401 for unavailable keys.** Rejected by R1: the response of ADR-0005 R2 gives the client a retry
  signal.
- **A2. Run policy evaluation after token verification fails.** Rejected by R2: policy evaluation would process a
  request whose token failed verification.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures (R1).
````

### Message to the user

The record is proposed. Who approves it?

The unavailable-keys exception preserves ADR-0005 R2. The accepted record stays unchanged. Replace the ADR link placeholder with the actual file path.
