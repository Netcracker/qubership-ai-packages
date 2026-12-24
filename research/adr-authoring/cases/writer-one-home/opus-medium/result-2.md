## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-reach-any-tenant.md

````markdown
# Let M2M tokens reach any tenant and limit every other token to its own tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: TITLE-TBD](0004-TBD.md)
- [example/platform ADR-0012: TITLE-TBD](LINK-TBD)

## Context

token-gate checks the token of each request before policy evaluation. The token in `Authorization` is either a realm
token or a service account token, and the request can name a tenant other than the token's own.

## Decision

We will treat every service account token, and every realm token with the M2M role, as an M2M token. An M2M token may
name any tenant, and every other token reaches only its own tenant.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that meets R1.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A token in `Authorization` is an M2M token only when it is a service account token, or a realm
  token whose `realm_access.roles` holds `ROLE_M2M`. Every such token is an M2M token.

#### Which tenants a token reaches

- **R2** (`server`). A request whose token in `Authorization` is an M2M token may name any tenant, and never gets
  `CALLER_TENANT_MISMATCH`.
- **R3** (`server`). A request whose token in `Authorization` passes verification and is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH` when it names any tenant other than the one in the `tenant-id` claim of that token.

### Justification

A service account token needs no role to be an M2M token (R1), because the subject check of ADR-0004 R3 and the
namespace check of ADR-0004 R5 already limit which service account tokens are accepted.

## Consequences

Negative:

- The namespace list of ADR-0004 R5 also controls access to tenants: adding a namespace to it lets every service account
  of that namespace name any tenant (R1, R2). In return, service accounts need no separate role.

## Open points

- **O1.** Is it safe to treat every service account token as an M2M token without an audience check in token-gate? The
  meeting also relied on the audience of example/platform ADR-0012 R3, but that rule covers only the tokens that
  services of the platform request. It does not make token-gate refuse a token with another audience. Either the checks
  of ADR-0004 R3 and ADR-0004 R5 are enough, or token-gate also needs a rule that checks the audience.
  @example-architect decides. This affects R1 and R2.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. One open point blocks acceptance.

**Question for @example-architect (ADR-0007 O1):** are the subject and namespace checks enough to treat every service account token as an M2M token, or must token-gate also check the audience?

The notes say that example/platform ADR-0012 R3 gives every such token the audience `netcracker`. The rule covers only tokens that services of the platform request. A service account token obtained another way can have a different audience, and none of the rules you quoted makes token-gate refuse it. I therefore left the audience out of the justification. If a check is needed, it needs a rule of its own.

I left two statements from the notes out of the rules:

- **Service account tokens in the mode `legacy`:** ADR-0004 R1 and ADR-0003 R4 already produce `TOKEN_ISSUER_UNKNOWN`, so a new rule would only repeat them.
- **"A token that is not M2M never reaches another tenant":** ADR-0007 R3 already requires this.

Please check these before the merge:

- **Missing `tenant-id`:** under ADR-0007 R3, a token that is not M2M and has no `tenant-id` claim gets the 403 for every tenant it names. The notes don't mention this case, but it follows from their wording.
- **Layers:** I tagged the tenant rules, ADR-0007 R2 and ADR-0007 R3, as `server` without seeing the code. Change the tag to `verify` if the tenant comparison belongs there.
- **Placeholders:** replace `TITLE-TBD`, `0004-TBD.md`, and `LINK-TBD` under **Related ADRs**. I don't have the titles or file names of those records.

## Request 2

### File: docs/adr/0007-refuse-a-token-that-fails-verification-before-policy-evaluation.md

````markdown
# Refuse a token that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: TITLE-TBD](0005-TBD.md)

## Context

token-gate checks the token of each request before policy evaluation. A check can fail because of the token itself, or
because token-gate has no keys to verify the token with.

## Decision

We will answer a request whose token in `Authorization` fails verification with HTTP 401 and the code of the failed
check, before policy evaluation, except when the keys to verify the token are unavailable.

### Terms

- **fails verification**: a token fails verification when a check in the `verify` or `keys` layer refuses it.

### Rules

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of
  the check that failed, before policy evaluation. A request whose token gets `TOKEN_KEYS_UNAVAILABLE` gets the response
  of ADR-0005 R2 instead. This exception holds only while ADR-0005 R2 binds the change.

### Justification

The exception in R1 exists so that the client retries: the same token can pass once token-gate has the keys, while HTTP
401 would report the token as invalid.
````

### Message to the user

I drafted ADR-0007 as `Proposed`, with one rule and no open points. ADR-0007 R1 holds both the 401 and its exception, which points at ADR-0005 R2. No accepted record needs a change. If the team has already signed off, tell me the acceptance date, and I will set the status to `Accepted`.

Please check these before the merge:

- **Code for a refused namespace:** ADR-0004 R5, as you quoted it, names no error code, but ADR-0007 R1 requires the code of the failed check. Does the code already have one for this case? If not, which code should it be?
- **Missing token:** the notes cover a token that fails verification, so ADR-0007 R1 does not decide what a request with no token in `Authorization` gets. Should it get a 401 too, and with which code?
- **Extent of "fails verification":** I defined it as a refusal by a check in the `verify` or `keys` layer. Correct the term if the architect meant a different set of checks.
- **Placeholders:** replace `TITLE-TBD` and `0005-TBD.md` under **Related ADRs**. I don't have the title or file name of ADR-0005.
