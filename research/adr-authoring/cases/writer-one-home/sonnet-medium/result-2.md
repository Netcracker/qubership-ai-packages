## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat service account tokens and realm tokens with `ROLE_M2M` as M2M tokens, and limit other tokens to their own tenant

## Status

Proposed

### Related ADRs

- ADR-0004
- example/platform ADR-0012

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. The token is a realm token or a
service account token. Some callers act for more than one tenant, so token-gate has to tell their tokens apart from
tokens that are limited to one tenant.

## Decision

We will treat every service account token, and every realm token that holds the role `ROLE_M2M`, as an M2M token. An M2M
token may name any tenant, and any other token may reach only its own tenant.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token.
- **named tenant**: the tenant that a request names in `<where a request names its tenant>` (O2).

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token when `realm_access.roles` holds `ROLE_M2M`, and is
  not an M2M token otherwise.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose token in `Authorization` is not an M2M token, and whose named tenant differs from
  the token's `tenant-id` claim, gets HTTP 403 with `CALLER_TENANT_MISMATCH`. For a token with no `tenant-id` claim,
  every named tenant differs from the claim. A request with an M2M token may name any tenant.

### Justification

A service account token passes verification only after the subject check of ADR-0004 R3 and the namespace check of
ADR-0004 R5. The architect judged that these checks limit the callers enough to make R2 safe.

## Consequences

Negative:

- R2 gives access to every tenant to each service account whose token passes verification. No role limits that access, as
  `ROLE_M2M` does for a realm token (R1).

## Open points

- **O1.** Is a service account token without the audience `netcracker` an M2M token? The answers under consideration are
  that every service account token is one, as R2 states, or that only a token with the audience `netcracker` is one.
  example/platform ADR-0012 R3 covers the audience that services of the platform request, which does not by itself make
  token-gate check the audience of a token. @example-architect decides. Affects R2.
- **O2.** Where does a request name its tenant? @example-architect decides. Affects R3.
````

### Message to the user

The record is `Proposed`, and two open points block acceptance.

- **The audience argument (O1).** The notes say that example/platform ADR-0012 R3 gives every service account token the audience `netcracker`. The rule covers only tokens that a service of the platform requests, and it is not a check that token-gate makes. I left it out of the safety argument. Unless token-gate checks the audience, a token with another audience that passes ADR-0004 R3 and ADR-0004 R5 can name any tenant. I had only the rules quoted to me, so if another record already requires the audience check, cite that rule and close O1.
- **Tenant source (O2).** The notes do not say where a request names its tenant. Is it a header, a path segment, or something else?
- **Missing `tenant-id` claim.** I read "only the tenant of its own `tenant-id` claim" to mean that a non-M2M token without the claim gets `CALLER_TENANT_MISMATCH` for any named tenant (R3). Please confirm.
- **`legacy` mode.** The `TOKEN_ISSUER_UNKNOWN` result already follows from ADR-0004 R1 and ADR-0003 R4, so the record adds no rule for it.
- **Repeated statement.** "A token that is not M2M never reaches another tenant" is covered by R3 and has no rule of its own.
- **Layer.** I tagged the rules `verify`. Change the tag if the tenant check belongs in `server`.
- **Links.** Add the titles and links of ADR-0004 and example/platform ADR-0012 under **Related ADRs**. I did not have them.

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject a token that fails verification before policy evaluation, with HTTP 401 unless its keys are unavailable

## Status

Proposed

### Related ADRs

- ADR-0005

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Verification can fail at several
checks, each with its own code. A token can also fail because token-gate does not have the keys to verify it.

## Decision

We will reject a token that fails verification before policy evaluation, with HTTP 401 and the code of the failed check.
A token whose keys are unavailable gets a response that makes the client retry.

### Rules

#### Failed verification

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of
  the check that failed, before policy evaluation. A request whose token gets `TOKEN_KEYS_UNAVAILABLE` gets the response
  of ADR-0005 R2 instead; this exception holds only while ADR-0005 R2 binds the change.

### Justification

`TOKEN_KEYS_UNAVAILABLE` is an exception so that the client retries (R1).
````

### Message to the user

The record is `Proposed`. Once the team signs off, set it to `Accepted` and add the date.

- **Namespace check code.** R1 returns the code of the failed check, but the text of ADR-0004 R5 that I had names no code for a token from an unlisted namespace. Which code does it get? If no record or published interface names one, that choice needs to be recorded.
- **Layers.** I tagged R1 `verify` and `server`, on the assumption that `verify` produces the code and `server` writes the response.
- **Link.** Add the title and link of ADR-0005 under **Related ADRs**. I did not have them.
