## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-reach-other-tenants.md

````markdown
# Let only M2M tokens reach a tenant other than their own

## Status

Proposed

### Related ADRs

- ADR-0004
- example/platform ADR-0012

## Context

`token-gate` checks the token of each request before policy evaluation. Keycloak signs realm tokens, and the Kubernetes
API server signs service account tokens. Whether a caller may name any tenant depends on whether its token is a
machine-to-machine (M2M) token.

## Decision

We will treat service account tokens, and realm tokens that hold the role `ROLE_M2M`, as M2M tokens. Only an M2M token
may reach a tenant other than its own.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that is M2M under R1 or R2. No other token is an M2M token.
- **own tenant**: the tenant in the `tenant-id` claim of a token.

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token if and only if its `realm_access.roles` holds
  `ROLE_M2M`.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). A request with an M2M token in `Authorization` may name any tenant.
- **R4** (`verify`). A request whose token in `Authorization` is not an M2M token may reach only the token's own tenant.
  Such a request that names any other tenant gets HTTP 403 with `CALLER_TENANT_MISMATCH`. A token with no `tenant-id`
  claim has no own tenant, so a request with that token gets the same response for every tenant that it names.

### Justification

Treating every service account token as an M2M token (R2) relies on the subject check of ADR-0004 R3 and the namespace
list of ADR-0004 R5. The architect also cited the audience of example/platform ADR-0012 R3. That rule covers the tokens
that services of the platform request, not tokens that other workloads request.

## Consequences

Negative:

- Every service account in a namespace that the topology file lists can reach every tenant (R2, R3). Access is not
  limited per service account.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. If the meeting's decision is final, set it to `Accepted` and add the acceptance date.

**Please check the safety argument for R2.** The notes say example/platform ADR-0012 R3 gives every service account token the audience `netcracker`. The rule covers only tokens that services of the platform request. It also constrains what is requested, not what `token-gate` accepts. None of the rules in your notes makes `token-gate` refuse a token without that audience. If the audience is meant to be a safeguard, is there an existing rule that checks it? If not, should `token-gate` check it? I added no such rule, because the notes don't decide one.

**Left out:** the `legacy` mode behavior (`TOKEN_ISSUER_UNKNOWN` for a service account token). ADR-0003 R4 and ADR-0004 R1 already produce it, so restating it would give the requirement two homes.

**To verify before merging:**
- I tagged R3 and R4 `verify`. If the tenant comparison belongs in `internal/server`, change the tag.
- The Related ADRs entries have no links, because I don't have the filenames of ADR-0004 or the path of example/platform ADR-0012.
- I omitted the Owner and approver headings. If the existing records have them, add them with @example-architect.

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject a token that fails verification before policy evaluation

## Status

Proposed

### Related ADRs

- ADR-0005

## Context

`token-gate` checks the token of each request before policy evaluation. A check can fail because of the token itself, or
because `token-gate` has had no keys for the token's provider since it started.

## Decision

We will reject a token in `Authorization` that fails verification before policy evaluation. The response is HTTP 401,
except where keys are unavailable and the client should retry.

### Rules

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 before policy
  evaluation, with the code of the check that failed. The exception is a token that gets `TOKEN_KEYS_UNAVAILABLE`: its
  request gets the response of ADR-0005 R2 instead. This exception holds only while ADR-0005 R2 binds the change.

### Justification

The exception for `TOKEN_KEYS_UNAVAILABLE` makes the client retry (R1).
````

### Message to the user

I drafted ADR-0007 as `Proposed`. If the meeting's decision is final, set it to `Accepted` and add the acceptance date. ADR-0005 stays unchanged, because R1 yields to ADR-0005 R2.

**One question:** which code does a token get when it fails the namespace check of ADR-0004 R5? R1 returns "the code of the check that failed", but the text of ADR-0004 R5 that I have names no code. If no other rule names one, the team needs to choose it.

**To verify before merging:**
- I tagged R1 `verify` and `server`. Drop a tag if one of those layers produces both responses.
- The ADR-0005 entry has no link, because I don't have its filename.
