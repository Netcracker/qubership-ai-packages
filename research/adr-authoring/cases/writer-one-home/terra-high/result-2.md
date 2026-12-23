## Request 1

### File: docs/adr/0007-identify-m2m-tokens-and-limit-tenant-access.md

````markdown
# Identify M2M tokens and limit tenant access

## Status

Proposed

### Related ADRs

- [ADR-0003](<ADR-0003-path>)
- [ADR-0004](<ADR-0004-path>)
- [example/platform ADR-0012](<example-platform-ADR-0012-link>)

## Context

Token Gate checks tokens in `Authorization` before policy evaluation. Callers can name a tenant in a request.

A realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for a
service account.

## Decision

We will identify M2M tokens by their token type and claims. We will limit the tenants a verified non-M2M token can
reach.

### Terms

- **M2M token**: a token in `Authorization` classified by R1.
- **own tenant**: the tenant named by the token's `tenant-id` claim.

### Rules

#### M2M classification

- **R1** (`verify`). For a verified token in `Authorization`, Token Gate classifies the token as M2M if it is a realm
  token whose `realm_access.roles` contains `ROLE_M2M`, or if it is a service account token. Token Gate classifies any
  other verified token in `Authorization` as non-M2M.

#### Tenant access

- **R2** (`verify`). For a request with a verified M2M token in `Authorization`, the tenant check permits any named
  tenant.
- **R3** (`verify`, `server`). For a request with a verified non-M2M token in `Authorization` that names a tenant other
  than the token's own tenant, Token Gate returns HTTP 403 with `CALLER_TENANT_MISMATCH` and does not let the request
  reach that tenant.

### Justification

The classification lets service accounts act as M2M callers (R1). The architect cited the service account subject
check in ADR-0004 R3, the namespace restriction in ADR-0004 R5, and the audience of tokens requested by platform
services in example/platform ADR-0012 R3 as the basis for that choice.

M2M callers can name tenants without a tenant-match restriction (R2). Other callers remain confined to their own
tenant (R3).

The provider configuration in ADR-0004 R1 and the unknown-issuer response in ADR-0003 R4 govern service account tokens
in `legacy` mode.

### Alternatives considered

The meeting notes do not record an alternative.

## Consequences

Negative:

- A verified M2M token is not confined to its own tenant by the tenant check (R2). This permits M2M callers to name
  tenants, but makes the classification and the checks cited in the justification security-sensitive.

## Open points

- **O1.** Does @example-architect intend R1 to classify every verified service account token as M2M, including tokens
  not requested by a platform service? Should Token Gate also verify the `netcracker` audience? The cited platform
  rule covers tokens requested by platform services; the supplied facts do not establish that Token Gate checks the
  audience. This affects R1 and R2.
- **O2.** For a verified non-M2M token with a missing or invalid `tenant-id`, should Token Gate return
  `CALLER_TENANT_MISMATCH`, or reject the token with a separate verification error? @example-architect decides.
  This affects R3.
````

### Message to the user

ADR-0007 is proposed. The service account audience and the handling of a missing or invalid `tenant-id` remain open and block acceptance.

What are the paths of ADR-0003 and ADR-0004, and what is the link to example/platform ADR-0012? Please replace the link placeholders before merging.

## Request 2

### File: docs/adr/0007-return-verification-errors-before-policy-evaluation.md

````markdown
# Return token verification errors before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005](<ADR-0005-path>)

## Context

Token Gate checks the token in `Authorization` before policy evaluation. A verification check can return a code
identifying its failure.

## Decision

We will return verification failures before policy evaluation, using the failed check's code and the response for
unavailable keys defined by ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`verify`, `server`). When a token in `Authorization` fails verification, Token Gate stops before policy
  evaluation and returns HTTP 401 with the failed check's code, except when the code is `TOKEN_KEYS_UNAVAILABLE`.
  For that code, Token Gate returns the response specified by ADR-0005 R2.

### Justification

Returning the failed check's code identifies the verification failure (R1). The response for unavailable keys in
ADR-0005 R2 lets the client retry (R1).

### Alternatives considered

The meeting notes do not record an alternative.

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from the HTTP 401 response for other verification
  failures (R1). The distinction lets clients retry when keys are unavailable.
````

### Message to the user

ADR-0007 is proposed and preserves the response already specified by ADR-0005 R2.

What is the path of ADR-0005? Please replace the link placeholder before merging.
