## Request 1

### File: docs/adr/0007-classify-m2m-tokens-for-tenant-access.md

````markdown
# Classify M2M tokens for tenant access

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0003](<ADR-0003-path>)
- [ADR-0004](<ADR-0004-path>)
- [example/platform ADR-0012](<example-platform-ADR-0012-path>)

## Context

Token Gate checks tokens before policy evaluation. Requests can name a tenant other than the tenant in a token's
`tenant-id` claim.

### Goals

- **G1**. Allow machine-to-machine callers to make requests across tenants.
- **G2**. Keep other callers within their own tenant.

## Decision

We will classify verified realm and service account tokens as M2M tokens under R1. We will use that classification
to determine whether the token permits a request to name a tenant.

### Terms

- **Realm token**: a token signed by Keycloak for a realm.
- **Service account token**: a token signed by the Kubernetes API server for a service account.
- **M2M token**: a verified token classified as M2M under R1.

### Rules

#### Token classification

- **R1** (`verify`). The verifier classifies a verified token in `Authorization` as M2M if and only if it is a realm
  token whose `realm_access.roles` contains `ROLE_M2M`, or it is a service account token.

#### Tenant access

- **R2** (`verify`). The tenant check permits a request with an M2M token in `Authorization` to name any tenant.
- **R3** (`verify`, `server`). For a request with a verified token in `Authorization` that is not an M2M token, the
  tenant check permits only the tenant named by the token's `tenant-id` claim. If the request names another tenant,
  the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

R1 recognizes the role on a realm token and treats a service account token as an M2M token. The decision relies on
the service account subject check in ADR-0004 R3, the namespace restriction in ADR-0004 R5, and the token audience
contract in example/platform ADR-0012 R3.

R2 supports machine-to-machine requests across tenants (G1). R3 limits other verified callers to their own tenant
(G2).

The provider configuration in ADR-0004 R1 and the unknown-issuer response in ADR-0003 R4 govern a service account
token in `legacy` mode before it can be classified under R1.

### Alternatives considered

- **A1. Require every verified token to name only its own tenant.** R2 permits M2M tokens to name another tenant,
  supporting cross-tenant machine-to-machine requests (G1).
- **A2. Permit every verified token to name any tenant.** R3 rejects a different tenant for a token that is not M2M,
  preserving the tenant boundary for those callers (G2).

## Consequences

Negative:

- A service account token can pass the tenant check for any tenant (R2). The decision relies on the service account
  controls cited in the justification.

## Open points

- **O1.** Does the verifier check that a service account token has the audience `netcracker`, or does the team rely
  only on the issuance contract in example/platform ADR-0012 R3? `example-architect` decides; the answer affects
  the security basis for R1.
- **O2.** If a verified token that is not M2M has no usable `tenant-id` claim, should the tenant check reject every
  requested tenant with `CALLER_TENANT_MISMATCH`, or should another error apply? `example-architect` decides; the
  answer affects R3.
````

### Message to the user

The record is proposed. The audience check and the response for a missing or unusable `tenant-id` need decisions before acceptance. Should service account token verification check the `netcracker` audience, and which response should apply when a non-M2M token has no usable `tenant-id`?

The existing records remain accepted and unchanged. Replace the related-ADR link placeholders with the actual paths.

## Request 2

### File: docs/adr/0007-return-verification-errors-before-policy-evaluation.md

````markdown
# Return token verification errors before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1.

### Related ADRs

- [ADR-0005](<ADR-0005-path>)

## Context

Token Gate checks the token in `Authorization` before policy evaluation. A verification failure identifies the check
that failed.

### Goals

- **G1**. Let a client retry when verification cannot obtain keys.

## Decision

We will return a verification failure before policy evaluation, using the failed check's code and the response
specified in R1.

### Rules

#### Verification failures

- **R1** (`verify`, `server`). When verification of a token in `Authorization` fails, the server returns the code
  of the failed check before policy evaluation. The server returns HTTP 401, except for `TOKEN_KEYS_UNAVAILABLE`,
  which receives the response specified by ADR-0005 R2.

### Justification

R1 exposes the failed check to the client and preserves the retry response for unavailable keys (G1).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** R1 preserves the response for unavailable keys so that a
  client can retry (G1).

## Consequences

Negative:

- Clients must handle the unavailable-keys response separately from other verification failures (R1).
````

### Message to the user

The record is proposed. Replace the related-ADR link placeholder with the actual path. The existing accepted record remains unchanged.
