## Request 1

### File: docs/adr/0007-tenant-access-by-token-type.md

````markdown
# Let M2M tokens name any tenant and restrict other tokens to their own tenant

## Status

Proposed

### Related ADRs

- [ADR-0003: <title>](0003-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](<url>)

## Context

Token Gate verifies the token in `Authorization` before policy evaluation. The provider configuration for `legacy`
in ADR-0004 R1 and the unknown issuer check in ADR-0003 R4 determine whether a service account token in `legacy`
reaches the tenant check.

### Goals

- **G1**. Prevent a caller without an M2M token from reaching another tenant.

### Premises

- **P1** (R2, R3). The classification of service account tokens relies on the audience that
  example/platform ADR-0012 R3 specifies for tokens that platform services request. If the platform changes that
  audience, Token Gate could grant access across tenants to a service account token intended for another service.

## Decision

We will classify verified tokens in `Authorization` as M2M by token type and, for realm tokens, by role.
We will use that classification to limit which tenants a request can reach.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a verified token in `Authorization` that meets R1 or R2.

### Rules

#### M2M classification

- **R1** (`verify`). Token Gate classifies a verified realm token in `Authorization` as M2M if and only if
  `realm_access.roles` contains `ROLE_M2M`.
- **R2** (`verify`). Token Gate classifies every verified service account token in `Authorization` as M2M.

#### Tenant access

- **R3** (`verify`). The tenant check allows a request with an M2M token in `Authorization` to name any tenant.
- **R4** (`verify`, `server`). For a verified token in `Authorization` that is not M2M, Token Gate allows the
  request to reach only the tenant named by the token's `tenant-id` claim. If the requested tenant differs,
  the server returns HTTP 403 with `CALLER_TENANT_MISMATCH`.

### Justification

The subject check in ADR-0004 R3, the namespace check in ADR-0004 R5, and the audience in P1 give the architect
grounds to trust verified service account tokens for access across tenants (R2, R3).
````

### Message to the user

ADR-0007 is `Proposed` pending team sign-off. I treated the `legacy` outcome as a consequence of ADR-0004 R1 and ADR-0003 R4. Those rules already account for `TOKEN_ISSUER_UNKNOWN`.

I assigned the tenant check to `verify` and the HTTP 403 response to `server`. The repository facts give the layer mappings but leave the location of the tenant check open. The related ADR links use placeholders for the titles, filenames, and platform URL.

## Request 2

### File: docs/adr/0007-reject-tokens-that-fail-verification.md

````markdown
# Reject requests that fail token verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: <title>](0005-<slug>.md)

## Context

Token Gate checks the token in `Authorization` before policy evaluation. Clients need to distinguish a failed
verification check from a temporary lack of keys.

### Goals

- **G1**. Let clients retry when Token Gate lacks the keys it needs to verify a token.

## Decision

We will reject requests before policy evaluation when the token in `Authorization` fails verification.
We will return HTTP 401 with the failed check's code except when verification reports `TOKEN_KEYS_UNAVAILABLE`.

### Rules

#### Verification failures

- **R1** (`server`). When the token in `Authorization` fails verification, the server rejects the request before
  policy evaluation. The server returns HTTP 401 with the code of the failed check unless the code is
  `TOKEN_KEYS_UNAVAILABLE`. For that code, the server returns the response specified by ADR-0005 R2.

### Justification

The response for unavailable keys gives the client a retry interval (R1, G1).
````

### Message to the user

ADR-0007 is `Proposed` pending team sign-off. The general HTTP 401 rule covers the cases in ADR-0003 R4 and ADR-0004 R3. I used ADR-0005 R2 for the exception so the retry response has one source.

The link to ADR-0005 uses placeholders for its title and filename.
