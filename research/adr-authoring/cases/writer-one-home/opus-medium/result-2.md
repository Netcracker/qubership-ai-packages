## Request 1

### File: docs/adr/0007-only-m2m-tokens-may-name-another-tenant.md

````markdown
# Let only M2M tokens name a tenant other than their own

## Status

Proposed

### Related ADRs

- [ADR-0004: TITLE-TBD](0004-TBD.md)
- [example/platform ADR-0012: TITLE-TBD](TBD)

## Context

token-gate checks the token of each request before policy evaluation. The token comes from one of two issuers: Keycloak
or the Kubernetes API server. Keycloak can put roles and a `tenant-id` claim into a token. The Kubernetes API server
puts neither `realm_access.roles` nor `tenant-id` into a service account token, so one test on claims cannot identify
machine callers from both issuers.

## Decision

We will treat service account tokens, and realm tokens with the M2M role, as M2M tokens, and let only M2M tokens name a
tenant other than their own.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that R1 or R2 classifies as one.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token if its `realm_access.roles` claim holds
  `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). Every service account token in `Authorization` that passes verification is an M2M token.

#### Which tenants a token may name

- **R3** (`verify`). A request whose verified token in `Authorization` is not an M2M token gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` when it names a tenant other than the one in the token's `tenant-id` claim. A request whose
  verified token in `Authorization` is an M2M token passes this check for any tenant it names.

### Justification

A realm issues tokens to both people and services, so the role separates the two (R1).

A service account token identifies a workload, and token-gate already limits which of these tokens it accepts: by the
subject, in ADR-0004 R3, and by the namespace, in ADR-0004 R5. On the requesting side,
example/platform ADR-0012 R3 covers the audience of the tokens that the platform's services request. The architect
considers a service account token safe to treat as an M2M token on these grounds (R2).

Checking the tenant before policy evaluation keeps tenants apart even where a policy does not compare them (R3).

### Alternatives considered

- **A1. Require `ROLE_M2M` in a service account token too.** Rejected by R2: the Kubernetes API server does not put
  `realm_access.roles` into the token, so no service account token would be an M2M token.
- **A2. Let every verified token name any tenant, and leave the comparison to policy evaluation.** Rejected by R3: one
  policy without the comparison would let a user of one tenant reach another.

## Consequences

Negative:

- `ROLE_M2M` covers all tenants. A realm client that needs two tenants gets access to name every tenant (R1, R3). In
  return, token-gate needs no list of tenants per client.
- Adding a namespace to the topology file lets every service account in that namespace name any tenant (R2, R3). In
  return, a service needs no grant of its own.
````

### Message to the user

I drafted ADR-0007 with the status `Proposed`. The notes record the architect's decision but no sign-off by the team.

**Please check the safety argument for service account tokens with @example-architect.** The notes say that example/platform ADR-0012 R3 gives every such token the audience `netcracker`. That rule covers only the tokens that the platform's services request. It does not make token-gate check the audience. None of the rules I was given does, so a token with another audience, from a listed namespace, could be accepted and then name any tenant.

Does token-gate already check `aud`? If not, should it? That check would be a decision about which tokens to accept, so I would propose a separate record for it. ADR-0007 describes the audience rule only as a limit on the requesting side.

I left two statements of the notes out of the rules:

- **`TOKEN_ISSUER_UNKNOWN` in the mode `legacy`:** this already follows from ADR-0004 R1 and ADR-0003 R4, so a new rule would only repeat them.
- **"A token that is not M2M never reaches another tenant":** ADR-0007 R3 already requires this.

Please also check these points before you merge:

- **Links:** I don't have the titles and file names of ADR-0004 and example/platform ADR-0012. Replace `TITLE-TBD` and `TBD` under **Related ADRs**.
- **Terms:** if an existing record already defines "realm token" or "service account token", replace my definition with a pointer to that record.
- **Layer:** I tagged ADR-0007 R3 `verify`, as ADR-0003 R4 is tagged, without seeing the code. Is that where the tenant check will be?
- **Missing claim:** under ADR-0007 R3, a token that is not M2M and has no `tenant-id` claim gets the 403 for every tenant it names. Is that what you want?
- **Reasons:** the notes list no rejected alternatives. Both alternatives, the costs under **Consequences**, and the reasons for ADR-0007 R1 and ADR-0007 R3 are my own inferences, so please confirm or correct them.

## Request 2

### File: docs/adr/0007-refuse-unverified-tokens-before-policy-evaluation.md

````markdown
# Refuse a request whose token fails verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: TITLE-TBD](0005-TBD.md)

## Context

token-gate checks the token of each request before policy evaluation. A check can fail for two kinds of reasons. Either
the token itself is not acceptable, or token-gate has no keys to check it with. In the second case the same token can
pass later, once the keys arrive.

## Decision

We will refuse a request whose token in `Authorization` fails verification before policy evaluation, with HTTP 401 and
the code of the failed check, except where missing keys call for a retry.

### Terms

- **fails verification**: a check in the layer `verify` or `keys` refuses the token. A token that gets
  `TOKEN_KEYS_UNAVAILABLE` fails verification too.

### Rules

- **R1** (`verify`). A request whose token in `Authorization` fails verification does not reach policy evaluation and
  gets HTTP 401 with the code of the check that failed. Exception: a request whose token in `Authorization` gets
  `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead of HTTP 401. The exception holds only while
  ADR-0005 R2 binds the change.

### Justification

Policy evaluation relies on the claims of the token, and the claims of a token that failed verification cannot be
trusted (R1). The code of the failed check shows the client what to correct (R1).

Missing keys are a condition of token-gate, and the client can do nothing about its token. The exception lets the client
retry with the same token (R1).

### Alternatives considered

- **A1. Pass the request to policy evaluation with a flag that its token failed verification.** Rejected by R1: every
  policy would have to test the flag, and one that did not would act on untrusted claims.
- **A2. Return HTTP 401 for `TOKEN_KEYS_UNAVAILABLE` too.** Rejected by the exception in R1: the client would treat a
  valid token as a bad one instead of retrying.

## Consequences

Negative:

- The code shows an unauthenticated caller which check refused its token (R1). In return, the owner of a misconfigured
  client can find the cause from the response.
````

### Message to the user

I drafted ADR-0007 with the status `Proposed`. The notes record the architect's decision but no sign-off by the team.

The record has one rule. ADR-0007 R1 contains the exception for `TOKEN_KEYS_UNAVAILABLE` and points at ADR-0005 R2 for the response, so the status and the retry header stay defined in one place. ADR-0005 needs no edit.

**One question for @example-architect:** which code does a service account token get when its namespace is not in the topology file? ADR-0007 R1 requires the code of the failed check, but ADR-0004 R5, as I have it, names no code. If the code isn't defined elsewhere, it needs a decision. ADR-0004 is accepted, so that decision would go into a new record.

Please also check these points before you merge:

- **Link:** I don't have the title and file name of ADR-0005. Replace `TITLE-TBD` and `0005-TBD.md` under **Related ADRs**.
- **Layer:** I tagged ADR-0007 R1 `verify`, as the existing 401 rules ADR-0003 R4 and ADR-0004 R3 are tagged, without seeing the code. If `server` writes the 401 response or stops the request, add that tag.
- **Missing token:** the notes cover only a token that fails verification, so the record doesn't decide what a request with no token in `Authorization` gets. Is that settled elsewhere?
- **Reasons:** the notes give one reason, that the client should retry when keys are missing. The other reasons, both alternatives, and the cost under **Consequences** are my own inferences, so please confirm or correct them.
