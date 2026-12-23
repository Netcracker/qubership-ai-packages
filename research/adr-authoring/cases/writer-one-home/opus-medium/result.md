## Request 1

### File: docs/adr/0007-limit-non-m2m-tokens-to-their-own-tenant.md

````markdown
# Limit every token that is not an M2M token to its own tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: <title of ADR-0004>](<file name of ADR-0004>)

## Context

`token-gate` checks the token of each request before policy evaluation. A request names the tenant it wants to reach.
Some callers are services that work across tenants, and other callers belong to one tenant.

Two kinds of token arrive in `Authorization`. A realm token can carry the roles of its caller in `realm_access.roles`
and the caller's tenant in the `tenant-id` claim. The claims of a service account token name a Kubernetes namespace and
a service account, and no tenant.

## Decision

We will let M2M tokens reach every tenant, and limit every other token to the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that R1 classifies as one.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A token in `Authorization` that passes verification is an M2M token when it is a realm token whose
  `realm_access.roles` holds `ROLE_M2M`, or when it is a service account token. No other token is an M2M token.

#### Which tenants a token reaches

- **R2** (`verify`). A request whose token in `Authorization` is an M2M token does not get `CALLER_TENANT_MISMATCH`,
  whichever tenant the request names.
- **R3** (`verify`). A request whose token in `Authorization` passes verification and is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH` when the request names any tenant other than the one in the token's `tenant-id` claim.
  A token without a `tenant-id` claim has no tenant of its own, so every tenant that the request names gets this
  response.

### Justification

A realm token needs an explicit role to count as an M2M token, because Keycloak also signs tokens for callers that
belong to one tenant (R1). A service account token needs no role: it identifies a workload, and the subject check of
ADR-0004 R3 and the namespace check of ADR-0004 R5 limit which service account tokens pass verification (R1).

A service account token names no tenant, so there is no claim to compare with the tenant of the request (R2). Every
other caller belongs to the tenant that its token names, and the comparison keeps it out of the data of other tenants
(R3).

### Alternatives considered

- **A1. Accept the tenant that the request names for every verified token.** Rejected by R3: a caller of one tenant
  could reach another tenant by naming it.
- **A2. Compare the `tenant-id` claim for service account tokens too.** Rejected by R1 and R2: these tokens carry no
  such claim, so the comparison would refuse every request that names a tenant.

## Consequences

Negative:

- Every workload that can obtain a service account token of a listed namespace reaches every tenant (R1, R2). Adding a
  namespace to the topology file therefore grants access to all tenants. In return, these workloads need no role in
  Keycloak.
- Granting `ROLE_M2M` in Keycloak also grants access to all tenants (R1, R2).
- A caller that works in several tenants without an M2M token needs a separate token for each tenant (R3).

## Open points

- **O1.** What does a request get when its token is not an M2M token and has no `tenant-id` claim? R3 assumes HTTP 403
  with `CALLER_TENANT_MISMATCH` for every tenant that the request names. The alternative is to fail verification of the
  token with HTTP 401 and a code of its own. @example-architect decides. Affects R3.
````

### Message to the user

I drafted ADR-0007 with three rules: which tokens are M2M tokens (ADR-0007 R1), what an M2M token may reach (ADR-0007 R2), and what every other token may reach (ADR-0007 R3). It stays `Proposed` until the team signs off and ADR-0007 O1 is answered.

**One safety argument in the notes does not hold as written.** The notes say that example/platform ADR-0012 R3 gives every service account token the audience `netcracker`. That rule covers only the tokens "that a service of the platform requests". A token requested in any other way can carry another audience, and none of the rules you gave me makes `token-gate` check the audience. I left the argument out, so the Justification relies on the subject check of ADR-0004 R3 and the namespace check of ADR-0004 R5.

Questions for @example-architect:

1. Are those two checks enough to let a service account token reach every tenant, or should `token-gate` also require the audience `netcracker`? An audience check is a decision about verification, so I would propose a separate record for it.
2. What should a token that is not M2M get when it has no `tenant-id` claim? I assumed HTTP 403 with `CALLER_TENANT_MISMATCH` (ADR-0007 O1).
3. Which part of a request names the tenant, such as a header or a path segment? The notes don't say. If no existing record defines it, ADR-0007 R3 should.

I left two statements of the notes out of the rules:

- **Service account tokens in the mode `legacy`:** `TOKEN_ISSUER_UNKNOWN` already follows from the provider rule of ADR-0004 R1 and the unknown-issuer rule of ADR-0003 R4.
- **"A token that is not M2M never reaches another tenant":** this repeats ADR-0007 R3.

Please check before merging:

- Fill in the title and file name of ADR-0004 under **Related ADRs**. I did not have them.
- Confirm the layer `verify` on all three rules. I chose it without seeing the code.
- Confirm the alternatives, the listed costs, and the reasons beyond the two ADR-0004 checks. The notes gave none of these, so they are my inference.

## Request 2

### File: docs/adr/0007-refuse-failed-tokens-before-policy-evaluation.md

````markdown
# Refuse a request whose token fails verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0004: <title of ADR-0004>](<file name of ADR-0004>)
- [ADR-0005: <title of ADR-0005>](<file name of ADR-0005>)

## Context

`token-gate` checks the token of each request before policy evaluation. A token can fail for a reason that lies in the
token, such as its issuer or its subject. It can also fail because `token-gate` has no keys to check it with, and then
the same token can pass later.

A client needs to distinguish the two cases: it has to replace a bad token, and it can retry with a good one.

## Decision

We will refuse a request whose token in `Authorization` fails verification before policy evaluation, with HTTP 401 and
the code of the failed check, except where R1 leaves the response to another rule.

### Terms

- **fails verification**: a token fails verification when any check that `token-gate` makes on the token itself does not
  pass, including when no keys are available to check it.

### Rules

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification does not reach policy
  evaluation, and gets HTTP 401 with the code of the check that failed. While ADR-0005 R2 binds, that rule decides the
  response instead when the token gets `TOKEN_KEYS_UNAVAILABLE`.

### Justification

Policy evaluation decides on the claims of a token, and the claims of a token that failed verification cannot be trusted
(R1). The code of the failed check shows the client what to correct (R1).

Missing keys say nothing about whether the token is valid. The exception for `TOKEN_KEYS_UNAVAILABLE` lets the client
retry with the same token (R1).

### Alternatives considered

- **A1. Send HTTP 401 for `TOKEN_KEYS_UNAVAILABLE` too.** Rejected by the exception in R1: the client would treat a
  token that may be valid as a bad one, and would not know to retry.
- **A2. Pass the request to policy evaluation as an anonymous request.** Rejected by R1: every policy would have to
  handle failed tokens, and the client would not learn that its token failed.
- **A3. Send one common code for every failed check.** Rejected by R1: the client could not tell which check failed.

## Consequences

Negative:

- The code also shows a caller who probes the service which check refused the token (R1). In return, the owner of a
  client can find the fault without access to the logs of `token-gate`.

## Open points

- **O1.** Which code does a service account token get when it fails the namespace check of ADR-0004 R5? That rule names
  no code. The answers are a new code, which this record would then name, or `TOKEN_SUBJECT_INVALID`, the existing code
  for the subject of a service account token. @example-architect decides. Affects R1.
````

### Message to the user

I drafted ADR-0007 with one rule, ADR-0007 R1. It covers the refusal before policy evaluation, HTTP 401 with the code of the failed check, and the exception for `TOKEN_KEYS_UNAVAILABLE`. The exception points at the retry response of ADR-0005 R2 without copying its status or header. Policy evaluation is skipped in the exception too. The accepted records stay as they are.

The record stays `Proposed` until the team signs off and ADR-0007 O1 is answered.

Questions for @example-architect:

1. Which code should a service account token get when it fails the namespace check of ADR-0004 R5? The rule names none, and ADR-0007 R1 needs one. The options are a new code, whose name I would need from you, or `TOKEN_SUBJECT_INVALID` (ADR-0007 O1).
2. Is a request with no token in `Authorization` already covered by another record? The notes speak only of a token that fails, so ADR-0007 R1 does not decide that case.

Please check before merging:

- Fill in the titles and file names of ADR-0004 and ADR-0005 under **Related ADRs**. I did not have them.
- Confirm the layers `verify` and `server` on ADR-0007 R1. I chose them from the tags of the existing rules, without seeing the code.
- Confirm the alternatives, the listed cost, and the reasons other than the client's retry. The notes gave only the retry, so the rest is my inference.
