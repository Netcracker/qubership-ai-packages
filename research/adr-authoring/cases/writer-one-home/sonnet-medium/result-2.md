## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-reach-other-tenants.md

````markdown
# Let only M2M tokens reach a tenant other than their own

## Status

Proposed

### Related ADRs

- ADR-0003
- ADR-0004

## Context

`token-gate` checks the token of each request before policy evaluation. The token in `Authorization` can be a realm
token or a service account token. A request names a tenant, and the gate needs to know which callers are machines that
may act for a tenant other than their own.

## Decision

We will treat service account tokens, and realm tokens that hold `ROLE_M2M`, as M2M tokens. Only a request with an M2M
token may reach a tenant other than the one in its token.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 classifies as an M2M token.
- **requested tenant**: the tenant that a request names in `<where a request names its tenant>` (O1).

### Rules

#### M2M tokens

- **R1** (`verify`). A token in `Authorization` is an M2M token if it is a service account token, or a realm token whose
  `realm_access.roles` holds `ROLE_M2M`. No other token is an M2M token.

#### Tenant access

- **R2** (`server`). A request whose token in `Authorization` passes verification and is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH` when its requested tenant differs from the tenant in the token's `tenant-id` claim. A
  token with no `tenant-id` claim has no tenant of its own, so every requested tenant differs from it. A request with an
  M2M token may name any tenant.

### Justification

A realm states that a token belongs to a machine by giving it `ROLE_M2M` (R1).

Treating every service account token as an M2M token is safe because of what the gate already checks before it accepts
one: the subject (ADR-0004 R3) and the namespace (ADR-0004 R5) (R1). In the mode `legacy`, no service account token
gets as far as R2, because of the providers of that mode (ADR-0004 R1) and the issuer check (ADR-0003 R4).

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- Every service account token that the gate accepts can reach every tenant (R1, R2). A compromised workload in a listed
  namespace can therefore act for any tenant.
- Whoever can assign `ROLE_M2M` in a realm can grant access to every tenant (R1, R2).
- A client whose token is not an M2M token and that names another tenant gets HTTP 403 (R2). This includes a client that
  has such access before the upgrade.

## Open points

- **O1.** Where does a request name its tenant, for example in a header or in the path? @example-architect decides.
  Affects R2.
- **O2.** What does a request that names no tenant get when its token is not an M2M token? The answers under
  consideration are that it passes the tenant check, or that it gets HTTP 403 with `CALLER_TENANT_MISMATCH`.
  @example-architect decides. Affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Two open points block acceptance:

- **ADR-0007 O1:** Where does a request name its tenant: a header, the path, or something else?
- **ADR-0007 O2:** What does a non-M2M token get when the request names no tenant? Does it pass, or get 403?

I changed these parts of your notes:

- **The audience argument is left out.** example/platform ADR-0012 R3 covers only tokens that services of the platform request, not every service account token the gate accepts. None of the rules you quoted makes `token-gate` check the audience either. If the safety of ADR-0007 R1 depends on the audience `netcracker`, the gate needs its own rule that checks it. Should it have one?
- **The `legacy` mode behavior got no rule.** ADR-0003 R4 and ADR-0004 R1 already settle it, so the record only cites them.
- **"A token that is not M2M never reaches another tenant"** is covered by ADR-0007 R2 and is not stated twice.

Please also check:

- **Upgrade impact:** do any current clients with non-M2M tokens act for other tenants? If so, they start getting 403, and you may want to decide on a transition.
- **Layers:** I had no code to read, so `verify` for ADR-0007 R1 and `server` for ADR-0007 R2 are my assumption.
- **Links:** I did not have the titles or filenames of ADR-0003 and ADR-0004, so add them under **Related ADRs**.

## Request 2

### File: docs/adr/0007-reject-tokens-that-fail-verification-before-policy-evaluation.md

````markdown
# Reject a token that fails verification before policy evaluation

## Status

Accepted

### Date

2026-12-23

### Related ADRs

- ADR-0005

## Context

`token-gate` checks the token of each request before policy evaluation. A check can fail because of the token itself, or
the gate can be unable to verify the token because it has no keys for the provider. In the second case, the same request
can succeed later.

## Decision

We will reject a request whose token in `Authorization` fails verification before policy evaluation, with HTTP 401 and
the code of the failed check. A token that cannot be verified for lack of keys gets a response that makes the client
retry.

### Terms

- **fails verification**: a token fails verification when a check that the gate runs on it before policy evaluation does
  not pass. This includes a token that gets `TOKEN_KEYS_UNAVAILABLE`.

### Rules

#### Rejected tokens

- **R1** (`server`, `verify`). A request whose token in `Authorization` fails verification does not reach policy
  evaluation.
- **R2** (`server`, `verify`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code
  of the check that failed. The exception is a request whose token gets `TOKEN_KEYS_UNAVAILABLE`: it gets the response
  of ADR-0005 R2 instead.

### Justification

The exception for `TOKEN_KEYS_UNAVAILABLE` lets the client retry a request that can succeed once the gate has the keys
(R2).

### Alternatives considered

- **A1. Return HTTP 401 for every token that fails verification, including one that gets `TOKEN_KEYS_UNAVAILABLE`.** The
  client would not be told to retry. Rejected by R2.

## Consequences

Negative:

- The code in the response shows the caller which check the token failed (R2).
````

### Message to the user

I wrote ADR-0007 as `Accepted` and dated it 2026-12-23, which is today. Change the date if the decision was accepted at an earlier meeting. If the team has not signed off yet, set the status to `Proposed` and remove the date.

- **Existing rules:** ADR-0003 R4 and ADR-0004 R3 already require 401 for their own cases. They agree with ADR-0007 R2, so the new record replaces nothing.
- **Other records:** I saw only the rules you quoted. Check that no other rule gives a failed verification a different response.
- **Policy evaluation:** ADR-0007 R1 also covers `TOKEN_KEYS_UNAVAILABLE`. I read your exception as changing only the response, not letting the request through to policy evaluation.
- **Layers:** I had no code to read, so the `server` and `verify` tags are my assumption.
- **Link:** I did not have the title or filename of ADR-0005, so add them under **Related ADRs**.
