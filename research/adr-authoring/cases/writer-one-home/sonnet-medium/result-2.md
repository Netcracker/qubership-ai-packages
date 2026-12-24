## Request 1

### File: docs/adr/0007-limit-non-m2m-tokens-to-their-own-tenant.md

````markdown
# Limit every token that is not an M2M token to the tenant of its `tenant-id` claim

## Status

Proposed

### Related ADRs

- ADR-0004
- example/platform ADR-0012

## Context

token-gate checks the token of each request before policy evaluation. A token in `Authorization` can be a realm token or
a service account token. Which of these are M2M tokens determines which callers can name a tenant other than their own.

## Decision

We will let only M2M tokens name any tenant, and limit every other token to the tenant of its `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that R1 or R2 makes an M2M token.

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token if and only if its `realm_access.roles` holds
  `ROLE_M2M`.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). A request that names a tenant in `<where a request names its tenant>`, other than the tenant in the
  `tenant-id` claim of its token in `Authorization`, gets HTTP 403 with `CALLER_TENANT_MISMATCH`, unless that token is
  an M2M token. For a token that is not an M2M token and has no `tenant-id` claim, every named tenant is another tenant.

### Justification

The subject check of ADR-0004 R3 and the namespace check of ADR-0004 R5 limit which service account tokens token-gate
accepts, so R2 treats every accepted one as an M2M token.

## Consequences

Negative:

- Any workload that holds an accepted service account token can name any tenant (R2, R3).
- A caller whose token is not an M2M token and has no `tenant-id` claim can reach no tenant by name (R3).

## Open points

- **O1.** Where does a request name its tenant (such as a header or a path segment), and what does a request that names
  no tenant get when its token is not an M2M token? @example-architect decides. Affects R3.
- **O2.** R2 assumes that every service account token that token-gate accepts was issued for use within the platform.
  example/platform ADR-0012 R3 covers the audience only of tokens that a service of the platform requests. It does not
  cover other tokens from a listed namespace, such as one that Kubernetes mounts into a pod by default. Is such a token
  an M2M token? The answers are: yes, as R2 states; no, only a token with the audience `netcracker` is an M2M token; or
  token-gate already rejects such a token, under a rule to be named here. @example-architect decides. Affects R2 and R3.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Two open points block acceptance.

**Please check the safety argument for service account tokens.** The notes say that example/platform ADR-0012 R3 gives every service account token the audience `netcracker`. The rule covers only tokens that a service of the platform requests, and it doesn't say that token-gate rejects other audiences. If token-gate doesn't check the audience, any pod in a listed namespace could present its default token and name any tenant. I kept R2 as decided, left that claim out of the Justification, and raised it as O2.

**Questions for @example-architect:**

- Where does a request name its tenant, and what happens to a non-M2M request that names none? (O1)
- Does token-gate require the audience `netcracker` on service account tokens? (O2)

**Other notes:**

- **`legacy` mode:** I wrote no rule for `TOKEN_ISSUER_UNKNOWN`. ADR-0003 R4 and ADR-0004 R1 already produce that result.
- **Layer:** I tagged R3 as `verify`. Change it if the tenant check belongs in `server`.
- **Conflicts:** I could check only the existing rules quoted to me. Please check the other records for rules about tenants or M2M callers.
- **Links:** I don't have the titles or file names of the related records, so add the links under **Related ADRs**.

## Request 2

### File: docs/adr/0007-reject-tokens-that-fail-verification-with-401.md

````markdown
# Reject a token that fails verification with HTTP 401 before policy evaluation, unless its keys are unavailable

## Status

Proposed

### Related ADRs

- ADR-0004
- ADR-0005

## Context

token-gate checks the token of each request before policy evaluation. A check can fail because of the token itself, or
because token-gate has no keys to verify it with, which gives `TOKEN_KEYS_UNAVAILABLE`.

## Decision

We will reject a token in `Authorization` that fails verification with HTTP 401 before policy evaluation, except a token
that gets `TOKEN_KEYS_UNAVAILABLE`.

### Terms

- **verification**: the checks that token-gate applies to a token before policy evaluation.

### Rules

#### Failed verification

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 before policy
  evaluation, with the code of the check that failed. A request whose token gets `TOKEN_KEYS_UNAVAILABLE` gets the
  response of ADR-0005 R2 instead.

### Justification

A token that gets `TOKEN_KEYS_UNAVAILABLE` is treated differently so that the client retries (R1).

## Open points

- **O1.** Which code does a request get when its service account token comes from a namespace that the topology file does
  not list (ADR-0004 R5)? @example-architect decides. Affects R1.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. One open point blocks acceptance.

**Question for @example-architect:** which code does the namespace check of ADR-0004 R5 return? The rule as quoted to me names none, and R1 needs one (O1). If another part of the records or an existing contract already defines it, remove O1.

**Other notes:**

- **Missing token:** R1 covers a token that fails verification. It doesn't say what a request with no token in `Authorization` gets.
- **Conflicts:** none of the existing rules quoted to me contradicts R1. I couldn't check the other rules in those records.
- **Links:** I don't have the titles or file names of ADR-0004 and ADR-0005, so add the links under **Related ADRs**.
