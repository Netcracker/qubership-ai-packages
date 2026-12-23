## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Classify M2M tokens and restrict tenant access

## Status

Proposed

### Related ADRs

- [ADR-0003](<ADR-0003-path>)
- [ADR-0004](<ADR-0004-path>)
- [example/platform ADR-0012](<platform-ADR-0012-URL>)

## Context

The service verifies tokens in `Authorization` before policy evaluation. Realm tokens are signed by Keycloak for a
realm. Service account tokens are signed by the Kubernetes API server for a service account.

## Decision

We will classify realm tokens and service account tokens as M2M tokens according to their origin and claims. We will
allow M2M tokens to name any tenant and restrict other tokens to their own tenant.

### Terms

- **M2M token**: a token classified as M2M under R1.
- **Own tenant**: the tenant named by the `tenant-id` claim of the token in `Authorization`.

### Rules

#### Classification

- **R1** (`verify`). The verifier classifies a verified realm token in `Authorization` as an M2M token if and only if
  its `realm_access.roles` claim contains `ROLE_M2M`. The verifier classifies a verified service account token in
  `Authorization` as an M2M token.

#### Tenant access

- **R2** (`verify`). The tenant check permits a request with an M2M token in `Authorization` to name any tenant.
- **R3** (`verify`, `server`). For a request with a verified token in `Authorization` that is not an M2M token and
  names a tenant other than the token's own tenant, the server returns HTTP 403 with `CALLER_TENANT_MISMATCH` and
  prevents the request from reaching that tenant.

### Justification

The M2M classification and tenant check let service callers name tenants without a tenant restriction (R1, R2).
Other callers remain restricted to their own tenant (R3).

The service account classification relies on the subject and namespace checks in ADR-0004 R3 and ADR-0004 R5, and
on the audience of platform-requested service account tokens in example/platform ADR-0012 R3. That audience rule
covers tokens requested by platform services; the notes do not establish that it covers every service account token
the verifier accepts.

The provider configuration in ADR-0004 R1 and the unknown-issuer response in ADR-0003 R4 govern service account
tokens in `legacy` mode.

### Alternatives considered

No alternatives were recorded.

## Consequences

Negative:

- An M2M classification grants a caller access to name tenants beyond its own. This supports service-to-service
  requests but makes the trust placed in each qualifying token significant (R1, R2).

## Open points

- **O1.** Should @example-architect restrict service account M2M classification to tokens covered by example/platform
  ADR-0012 R3, or establish an equivalent audience guarantee for every accepted service account token? Does the
  verifier also need to check the audience? This affects R1 and R2.
- **O2.** For a non-M2M token with a missing or invalid `tenant-id` claim, should @example-architect require HTTP 403
  with `CALLER_TENANT_MISMATCH`, or another response? This affects R3.
````

### Message to the user

ADR-0007 is proposed. Its open points block acceptance: the platform audience rule covers tokens requested by platform services, and the notes do not specify how to handle a missing or invalid `tenant-id`.

@‍example-architect, should service account M2M classification be restricted to tokens covered by the platform rule, or should an equivalent audience guarantee apply to all accepted service account tokens? Should the verifier check that audience? For a non-M2M token with a missing or invalid `tenant-id`, should the server return `CALLER_TENANT_MISMATCH` or another response?

The existing records stay unchanged. Replace the three link placeholders with the actual record locations when they are available.

## Request 2

### File: docs/adr/0007-token-verification-failure-responses.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](<ADR-0005-path>)

## Context

The service checks the token in `Authorization` before policy evaluation. A verification failure can reflect an
unavailable key source, for which a retry is useful.

## Decision

We will return verification failures before policy evaluation, using the failed check's code and the response for
unavailable keys defined by ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`server`). When a token in `Authorization` fails verification, the server stops the request before policy
  evaluation. For a failure other than `TOKEN_KEYS_UNAVAILABLE`, the server returns HTTP 401 with the code of the
  failed check. For `TOKEN_KEYS_UNAVAILABLE`, the server returns the response specified by ADR-0005 R2.

### Justification

Returning the failed check's code identifies the verification failure to the client (R1). The exception preserves
the retry response for unavailable keys (R1).

### Alternatives considered

No alternatives were recorded.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures to retry it (R1).
````

### Message to the user

ADR-0007 is proposed. ADR-0005 remains unchanged; its existing rule owns the unavailable-keys response.

Replace the link placeholder with the actual location of ADR-0005 when it is available.
