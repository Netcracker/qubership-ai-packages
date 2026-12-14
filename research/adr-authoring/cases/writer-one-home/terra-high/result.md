## Request 1

### File: docs/adr/0007-classify-m2m-tokens-for-tenant-access.md

````markdown
# Classify M2M tokens for tenant access

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decided R1 and R2; approver to be confirmed.

### Related ADRs

- [ADR-0004: Service account tokens](<ADR-0004 path>)
- [example/platform ADR-0012: Platform service account tokens](<example/platform ADR-0012 path>)

## Context

Requests name a tenant and carry a token in `Authorization`. A caller may need to act across tenants, while other
callers are limited to their own tenant.

## Decision

We will classify verified tokens as M2M tokens by their issuer type and roles. We will use that classification to
apply the tenant restriction.

### Terms

- **realm token**: a token signed by Keycloak for a realm.
- **service account token**: a token signed by the Kubernetes API server for a service account.
- **M2M token**: a verified token in `Authorization` classified by R1.

### Rules

#### Classification

- **R1** (`verify`). For a verified token in `Authorization`, the service classifies the token as M2M if and only if
  it is a service account token, or it is a realm token whose `realm_access.roles` contains `ROLE_M2M`.

#### Tenant access

- **R2** (`verify`). For a request with a verified token in `Authorization`, the tenant check permits any requested
  tenant if the token is M2M. If the token is not M2M, the tenant check permits only the tenant named by its
  `tenant-id` claim and returns HTTP 403 with `CALLER_TENANT_MISMATCH` for any other requested tenant.

### Justification

M2M callers need to act across tenants, while other callers are confined to their own tenant (R1, R2). The decision
relies on the service account subject and namespace checks in ADR-0004 R3 and R5, and on the platform token audience
in example/platform ADR-0012 R3 (R1).

### Alternatives considered

- **A1. Restrict every token to its `tenant-id` claim.** Rejected by R2: M2M callers need to act across tenants.
- **A2. Permit every verified token to name any tenant.** Rejected by R2: tokens that are not M2M are restricted to
  their own tenant.

## Consequences

Negative:

- A service account token classified as M2M can pass the tenant check for any tenant (R1, R2). The scope of accepted
  service account tokens and the audience check need confirmation before acceptance.

## Open points

- **O1.** Does verification enforce the `netcracker` audience for every service account token accepted by
  token-gate, and are accepted service account tokens limited to those covered by example/platform ADR-0012 R3?
  `example-architect` decides whether those guarantees are sufficient or whether R1 needs a narrower scope.
- **O2.** For a verified non-M2M token with a missing or invalid `tenant-id`, should the tenant check return
  `CALLER_TENANT_MISMATCH`, or should another check reject the token? `example-architect` decides; this affects R2.
````

### Message to the user

The record is proposed. Before acceptance, `example-architect` needs to resolve the audience and token-scope question in O1 and the missing or invalid `tenant-id` behavior in O2. Is `@example-architect` also the owner and approver? Please provide the paths of ADR-0004 and example/platform ADR-0012 for the links.

The legacy-mode issuer outcome is already governed by ADR-0003 R4 and ADR-0004 R1, so it does not need a new rule.

## Request 2

### File: docs/adr/0007-respond-to-token-verification-failures.md

````markdown
# Respond to token verification failures before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: decided R1 and R2; approver to be confirmed.

### Related ADRs

- [ADR-0005: Server responses](<ADR-0005 path>)

## Context

A client needs a response when verification of its `Authorization` token fails. A failure caused by unavailable keys
can be temporary.

## Decision

We will return verification failures before policy evaluation. We will use HTTP 401 and the failed check's code,
except for the response to unavailable keys.

### Rules

#### Verification failures

- **R1** (`server`). When verification of a token in `Authorization` fails, the server returns the response before
  policy evaluation.
- **R2** (`server`). When verification of a token in `Authorization` fails with a code other than
  `TOKEN_KEYS_UNAVAILABLE`, the server returns HTTP 401 with the code of the failed check. For
  `TOKEN_KEYS_UNAVAILABLE`, the server returns the response specified by ADR-0005 R2.

### Justification

Returning the failed check's code lets the client distinguish verification failures (R2). The response for
unavailable keys supports retrying a temporary failure (R2).

### Alternatives considered

- **A1. Return HTTP 401 for every verification failure.** Rejected by R2: unavailable keys use the retry response.
- **A2. Run policy evaluation after verification fails.** Rejected by R1: an unverified token cannot supply a
  verified identity to policy evaluation.

## Consequences

Negative:

- Clients need to handle the retry response as well as HTTP 401 for verification failures (R2).
````

### Message to the user

The record is proposed. Is `@example-architect` also the owner and approver? Please provide the path of ADR-0005 for the link.
