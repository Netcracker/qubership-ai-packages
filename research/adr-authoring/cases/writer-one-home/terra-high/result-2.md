## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Classify M2M tokens and restrict other tokens to their own tenant

## Status

Proposed

### Related ADRs

- [ADR-0004, in the ADR reading guide](README.md)
- [example/platform ADR-0012](https://github.com/example/platform)

## Context

The service checks the token in `Authorization` before policy evaluation. Realm tokens and Kubernetes service account
tokens have different issuers and claims.

## Decision

We will classify M2M tokens by their token type and claims. We will allow M2M tokens to name any tenant and restrict
other tokens to their own tenant.

### Terms

- **Realm token**: a token signed by Keycloak for a realm.
- **Service account token**: a token signed by the Kubernetes API server for a service account.
- **M2M token**: a token in `Authorization` classified by R1.

### Rules

#### Classification

- **R1** (`verify`). The verifier classifies a verified token in `Authorization` as an M2M token if and only if it is
  a service account token or a realm token whose `realm_access.roles` contains `ROLE_M2M`.

#### Tenant access

- **R2** (`verify`). The tenant check permits an M2M token in `Authorization` to name any tenant.
- **R3** (`verify`). When a verified token in `Authorization` is not an M2M token, the tenant check permits it to
  reach only the tenant named by its `tenant-id` claim. A request for another tenant gets HTTP 403 with
  `CALLER_TENANT_MISMATCH`.

### Justification

The `ROLE_M2M` role identifies realm tokens intended for machine-to-machine access, while service account tokens
receive the same classification (R1). The architect's rationale for service account tokens relies on the subject
constraint of ADR-0004 R3, the namespace restriction of ADR-0004 R5, and the audience provision of
example/platform ADR-0012 R3.

The tenant restriction preserves tenant isolation for tokens that are not M2M, while M2M tokens can name tenants
without that restriction (R2, R3).

### Alternatives considered

- **A1. Restrict every token to its `tenant-id` claim.** R2 permits M2M tokens to name any tenant.

## Consequences

Negative:

- A service account token classified as M2M can name any tenant (R1, R2). The classification relies on the
  service account safeguards cited in the justification.

## Open points

- **O1.** Does @example-architect intend R1 and R2 to cover service account tokens beyond those requested by
  platform services? example/platform ADR-0012 R3 covers tokens requested by platform services; the notes do not
  establish that all service account tokens carry its audience or that token-gate checks that audience.
- **O2.** For R3, should a missing or invalid `tenant-id` claim cause the same HTTP 403 response, or should another
  response apply? @example-architect decides.
````

### Message to the user

ADR-0007 is proposed. Its open points ask @example-architect to confirm the scope and safeguards for service account tokens and the response to a missing or invalid `tenant-id` claim.

In `legacy` mode, the existing provider and issuer rules govern service account tokens: ADR-0004 R1 and ADR-0003 R4. Those accepted records remain unchanged.

## Request 2

### File: docs/adr/0007-verification-failure-responses.md

````markdown
# Return verification failures before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003, in the ADR reading guide](README.md)
- [ADR-0005, in the ADR reading guide](README.md)

## Context

The service checks the token in `Authorization` before policy evaluation. A verification failure identifies the
check that failed.

### Goals

- **G1**. Let a client retry when verification cannot proceed because keys are unavailable.

## Decision

We will return verification failures before policy evaluation, using the failed check's code. The response for
unavailable keys follows ADR-0005 R2.

### Rules

#### Verification failures

- **R1** (`server`). When a token in `Authorization` fails verification, the server returns the failure before
  policy evaluation.
- **R2** (`server`). When a token in `Authorization` fails verification, the server returns HTTP 401 with the code
  of the failed check, except for the cases governed by ADR-0003 R4 and ADR-0005 R2.

### Justification

Returning a failure before policy evaluation prevents policy evaluation from acting on a token that failed
verification (R1). The response identifies the failed check (R2). The unavailable-keys response of ADR-0005 R2
gives the client a retry signal (G1).

### Alternatives considered

- **A1. Return HTTP 401 for unavailable keys.** The response of ADR-0005 R2 gives the client a retry signal (G1).

## Consequences

Negative:

- Clients must handle both the verification failure response in R2 and the unavailable-keys response of
  ADR-0005 R2. The distinction gives clients a retry signal when keys are unavailable (G1).
````

### Message to the user

ADR-0007 is proposed. ADR-0003 R4 already specifies the unknown-issuer response, and ADR-0005 R2 already specifies the unavailable-keys response. Those accepted records remain unchanged.
