## Request 1

### File: docs/adr/0007-limit-cross-tenant-access-to-m2m-tokens.md

````markdown
# Let only M2M tokens reach a tenant other than their own

## Status

Proposed

### Related ADRs

- [ADR-0004: TBD](0004-TBD.md)
- example/platform ADR-0012: TBD

## Context

token-gate checks the token of each request before policy evaluation. Services of the platform call on behalf of many
tenants, while other callers belong to one tenant. Realm tokens carry roles that can mark a caller as a service. Service
account tokens carry no realm roles.

## Decision

We will let a request name any tenant when its token is an M2M token, and hold every other token to the tenant of its
own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that passed verification and that R1 or R2 classifies as M2M.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` that passed verification is an M2M token when its
  `realm_access.roles` holds `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). Every service account token in `Authorization` that passed verification is an M2M token.

#### Which tenants a token reaches

- **R3** (`server`). A request whose verified token in `Authorization` is not an M2M token gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` when it names any tenant other than the one in the token's `tenant-id` claim. A request whose
  token is an M2M token passes this tenant check for any tenant.

### Justification

A service account token needs no role to be an M2M token (R2), because the subject check of ADR-0004 R3 and the namespace
check of ADR-0004 R5 already limit which service accounts can call.

## Consequences

Negative:

- Listing a namespace in the topology file gives every service account in it access to all tenants at the tenant check
  (R2, R3). In return, services need no second list of M2M callers.

## Open points

- **O1.** Does the safety of R2 depend on the audience of a service account token? The architecture meeting gave
  example/platform ADR-0012 R3 as a reason, but that rule is about the tokens that services of the platform request, not
  about the tokens that token-gate accepts. Either the audience is no part of the reason and R2 stands as written, or
  token-gate must check the audience and a rule has to require it. @example-architect decides. Affects R2.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. ADR-0007 O1 blocks acceptance.

**The audience argument does not hold as written.** The notes call service account tokens safe partly because example/platform ADR-0012 R3 gives them the audience `netcracker`. That rule covers only the tokens that platform services request. It does not make token-gate refuse a token with another audience, and none of the token-gate rules I was given checks the audience. I based the justification on ADR-0004 R3 and ADR-0004 R5 only.

**Left out of the rules**
- **`TOKEN_ISSUER_UNKNOWN` in the mode `legacy`:** ADR-0004 R1 and ADR-0003 R4 together already give this result. ADR-0007 R2 covers only tokens that passed verification, so it does not conflict.
- **"A token that is not M2M never reaches another tenant":** ADR-0007 R3 already says this.

**Questions**
1. For @example-architect: should token-gate check the audience of service account tokens, or should the audience be dropped as a reason?
2. Which part of the request names the tenant? If no accepted record settles this, ADR-0007 R3 needs to.
3. Is it intended that a token that is neither M2M nor carries a `tenant-id` claim gets `CALLER_TENANT_MISMATCH` for every tenant? ADR-0007 R3 reads that way.
4. Do any callers without an M2M token reach other tenants today? If so, they will start to get HTTP 403, and the record should list that cost.

**To check before the merge**
- Replace the `TBD` titles and filename under **Related ADRs**, and add the link to the platform record. I did not have them.
- I could not see the code, so confirm the layers: `verify` for ADR-0007 R1 and ADR-0007 R2, and `server` for ADR-0007 R3.
- If ADR-0004 already defines "realm token" or "service account token", replace my definition with a pointer to it.

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject a token that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: TBD](0005-TBD.md)

## Context

token-gate checks the token of each request before policy evaluation. A check can fail because of the token itself, or
because token-gate has no keys to verify the token with.

## Decision

We will reject a request whose token in `Authorization` fails verification with HTTP 401 before policy evaluation, except
where token-gate has no keys to verify the token with.

### Rules

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of
  the check that failed, before policy evaluation. While ADR-0005 R2 binds, a request whose token gets
  `TOKEN_KEYS_UNAVAILABLE` is an exception, and ADR-0005 R2 decides its response.

### Justification

The exception in R1 lets a client retry when token-gate could not check its token. HTTP 401 would tell that client that
the token itself was refused.
````

### Message to the user

I drafted ADR-0007 as `Proposed`, with one rule. It has no open points, so you can set it to `Accepted` and add the date once the team has signed off.

ADR-0007 R1 points at ADR-0005 R2 for `TOKEN_KEYS_UNAVAILABLE` and does not repeat the response, so the two rules cannot drift apart. No accepted record needs a change: ADR-0003 R4 and ADR-0004 R3 already give HTTP 401 with their own codes, which agrees with ADR-0007 R1.

**Questions**
1. Which code does a service account token get when its namespace is not in the topology file? ADR-0004 R5 names none, and ADR-0007 R1 returns the code of the failed check. If the code is not decided elsewhere, it needs a decision.
2. What does a request with no token in `Authorization` get? The notes cover only a token that fails verification, so ADR-0007 R1 does not cover that request.
3. Has the team signed off, or only @example-architect?

**To check before the merge**
- Replace the `TBD` title and filename of ADR-0005 under **Related ADRs**. I did not have them.
- I could not see the code, so confirm the layers of ADR-0007 R1. I tagged it `verify` for the result of the check, and `server` for the response and its order before policy evaluation.
