## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat service account tokens and realm tokens with `ROLE_M2M` as M2M tokens, and limit every other token to its own tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0003: <title>](<0003-filename>.md)
- [ADR-0004: <title>](<0004-filename>.md)
- [example/platform ADR-0012: <title>](<link to example/platform ADR-0012>)

## Context

token-gate verifies the token in `Authorization` of each request before policy evaluation. Two kinds of token arrive
there: realm tokens, which Keycloak signs for a realm, and service account tokens, which the Kubernetes API server signs
for a service account. A request names the tenant it addresses. Machine-to-machine (M2M) clients, such as platform
services, call on behalf of every tenant. A user's token belongs to one tenant, and its `tenant-id` claim names that
tenant. No record states which tokens may address a tenant other than their own.

## Decision

We will treat every service account token, and every realm token whose `realm_access.roles` holds `ROLE_M2M`, as an M2M
token that may address any tenant, and we will limit every other token in `Authorization` to the tenant of its own
`tenant-id` claim.

### Terms

- **realm token**: a token in `Authorization` that Keycloak signs for a realm.
- **service account token**: a token in `Authorization` that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 makes an M2M token.
- **requested tenant**: the tenant that `<tenant input>` of a request names.

### Rules

#### M2M tokens

- **R1** (`verify`). A token in `Authorization` that passed verification is an M2M token when it is a service account
  token, or when it is a realm token whose `realm_access.roles` claim holds `ROLE_M2M`. No other token in
  `Authorization` is an M2M token.

#### Tenant access

- **R2** (`verify`). A request whose token in `Authorization` is an M2M token never gets `CALLER_TENANT_MISMATCH`,
  whatever its requested tenant and whatever `tenant-id` claim the token holds.
- **R3** (`verify`). A request whose token in `Authorization` passed verification and is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH` when its requested tenant differs from the tenant that the `tenant-id` claim of the
  token names, or when the token has no `tenant-id` claim.

### Justification

An M2M client acts for every tenant, so a limit to one tenant would break it (R1, R2). Treating every service account
token as an M2M token is safe enough for two reasons. The subject check of ADR-0004 R3 refuses a token that does not
come from a service account, and ADR-0004 R5 limits service account tokens to the namespaces that the topology file
lists. A realm token reaches every tenant only through a role that a Keycloak administrator grants (R1).

R1 needs no case per value of `M2M_AUTH_MODE`. In the mode `legacy`, a service account token stops at the issuer check
of ADR-0003 R4 before R1 applies, because of the provider count of ADR-0004 R1.

A token that is not an M2M token belongs to one tenant, and it reaches no other tenant (R3). A token that is not an M2M
token and has no `tenant-id` claim belongs to no tenant, so it reaches none (R3).

### Alternatives considered

- **A1. Let every verified token in `Authorization` name any tenant, and leave the tenant to policy evaluation.**
  Rejected by R3: a user's token would reach every tenant wherever a policy forgot the check.
- **A2. Require `ROLE_M2M`, or a similar claim, on a service account token too.** Rejected by R1: the Kubernetes API
  server issues no realm roles, and the namespace list of ADR-0004 R5 already limits which service accounts get in.

## Consequences

Positive:

- Granting or revoking cross-tenant access for a Keycloak client is a change to its roles in Keycloak, with no change to
  token-gate (R1).

Negative:

- A client that calls another tenant with a realm token without `ROLE_M2M` gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` (R3). A test that sends such a request for a tenant other than its `tenant-id` claim shows the
  change.
- Every service account in a namespace that the topology file lists reaches every tenant (R1, R2). Adding a namespace to
  that file grants this access.

## Open points

- **O1.** Which part of a request names its requested tenant, such as a header or a path segment, and what a request
  that names no tenant gets. `example-architect` decides. Affects R2 and R3, which hold the placeholder
  `<tenant input>`.
- **O2.** R3 assumes that a token that is not an M2M token and has no `tenant-id` claim gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` for every requested tenant. The alternative is to reject such a token during verification
  with a code of its own. `example-architect` decides. Affects R3.
- **O3.** The meeting cited example/platform ADR-0012 R3 as a reason why service account tokens are safe as M2M tokens.
  That rule covers the tokens that platform services request. It does not cover the tokens that token-gate accepts, so a
  service account token with another audience still passes R1. The answers are: (a) add a rule that a service account
  token is an M2M token only when its `aud` claim holds `netcracker`; (b) accept service account tokens of any audience,
  and leave that reason out. `example-architect` decides. Affects R1.
````

### Message to the user

I drafted ADR-0007 with the status `Proposed`. Three open points block acceptance:

- **O1.** The notes don't say which part of a request names the tenant. R2 and R3 hold the placeholder
  `<tenant input>` until you decide. Which part is it, and what should a request that names no tenant get?
- **O2.** R3 assumes that a token that is not M2M and has no `tenant-id` claim gets HTTP 403 with
  `CALLER_TENANT_MISMATCH`. Is that right?
- **O3.** example/platform ADR-0012 R3 covers the tokens that platform services request. Nothing in token-gate checks
  `aud`, so this rule does not support the safety argument for service account tokens. Should a service account token
  count as M2M only when its `aud` holds `netcracker`? If not, I'll take the reason out.

The note on the mode `legacy` adds no rule. ADR-0003 R4 and ADR-0004 R1 already give a service account token
`TOKEN_ISSUER_UNKNOWN` in that mode, so a new rule would only repeat them. The Justification cites them as the reason
why R1 has no case per mode.

I tagged every rule `verify` because the existing token checks with codes live there. If the tenant check will live in
`internal/server`, change the tags on R2 and R3.

I don't have the titles or filenames of ADR-0003 and ADR-0004, or the link to example/platform ADR-0012. The Related ADRs
lines hold placeholders that need filling. If ADR-0003 or ADR-0004 already defines "realm token" or "service account
token", I'll replace my definitions with pointers to that record.

## Request 2

### File: docs/adr/0007-reject-failed-tokens-before-policy-evaluation.md

````markdown
# Reject a request whose token in `Authorization` fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0004: <title>](<0004-filename>.md)
- [ADR-0005: <title>](<0005-filename>.md)

## Context

token-gate verifies the token in `Authorization` of each request before policy evaluation. The checks in `verify` and
`keys` reject a token with a code, such as `TOKEN_ISSUER_UNKNOWN` or `TOKEN_SUBJECT_INVALID`. Some records give the HTTP
status for their own check, and others give only a code or no code at all. The response to a failed token therefore
depends on which record covers the check, and no record states whether policy evaluation runs for a token that failed.

## Decision

We will reject a request whose token in `Authorization` fails verification before policy evaluation, with HTTP 401 and
the code of the check that failed. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response for unavailable keys
instead.

### Terms

- **verification**: the checks that the layers `verify` and `keys` run on a token in `Authorization`.
- **fails verification**: at least one check of verification rejects the token.

### Rules

#### Failed tokens

- **R1** (`server`). Policy evaluation does not run for a request whose token in `Authorization` fails verification.
- **R2** (`server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of the
  check that rejected the token. Where several checks reject it, the response carries the code of one of them. The
  exception is a token that gets `TOKEN_KEYS_UNAVAILABLE`: while ADR-0005 R2 binds, that request gets the response
  that ADR-0005 R2 states instead.

### Justification

Policy evaluation that ran on an unverified token could grant a request on claims that nobody signed (R1). HTTP 401 for
every failed check lets a client tell a rejected token from a policy denial. The code lets an operator find the check
that failed without reading logs (R2). A token that gets `TOKEN_KEYS_UNAVAILABLE` may be valid, and the response for
unavailable keys makes the client retry rather than drop its token (R2).

### Alternatives considered

- **A1. Return HTTP 401 with one generic code for every failed check.** Rejected by R2: an operator could not tell an
  unknown issuer from an invalid subject.
- **A2. Pass a request whose token failed verification to policy evaluation, and let the policy deny it.** Rejected by
  R1.
- **A3. Return HTTP 401 for `TOKEN_KEYS_UNAVAILABLE` too.** Rejected by R2: the client would treat a temporary outage of
  the keys as a bad token and stop retrying.

## Consequences

Positive:

- Policies need no case for unverified tokens (R1).

Negative:

- The code in a 401 response tells any caller which check rejected its token, for example that an issuer is unknown to
  token-gate (R2).

## Open points

- **O1.** ADR-0004 R5 names no code for a service account token from a namespace that the topology file does not list.
  Under R2 that code becomes part of the response, so it is a published interface. Which code is it? `example-architect`
  decides. Affects R2.
````

### Message to the user

I drafted ADR-0007 with the status `Proposed`. One open point blocks acceptance:

- **O1.** ADR-0004 R5 names no code for a service account token from an unlisted namespace, and R2 now returns that code
  to the client. Which code should it be?

The exception for `TOKEN_KEYS_UNAVAILABLE` sits inside R2 and points at ADR-0005 R2, so the two rules don't conflict.
ADR-0005 stays as it is.

ADR-0003 R4 and ADR-0004 R3 already give HTTP 401 for their own checks. R2 gives the same result for those cases, so
neither accepted record needs a change.

I tagged R1 and R2 `server`, the same as ADR-0005 R2, which maps a code to an HTTP response.

I don't have the titles or filenames of ADR-0004 and ADR-0005. The Related ADRs lines hold placeholders that need
filling.
