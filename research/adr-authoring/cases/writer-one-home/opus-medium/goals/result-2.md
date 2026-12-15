## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Let an M2M token reach any tenant, and keep every other token to the tenant of its `tenant-id` claim

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0004: <title of ADR-0004>](0004-<slug>.md)
- [example/platform ADR-0012: <title of example/platform ADR-0012>](<link to example/platform ADR-0012>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. A request names the tenant it
acts for. A token issued for one tenant carries that tenant in its `tenant-id` claim. Some callers are services that act
for every tenant. These machine-to-machine (M2M) callers call with a realm token or with a service account token.

## Decision

We will treat a realm token that holds the role `ROLE_M2M`, and every service account token, as an M2M token. An M2M
token may reach any tenant, and every other token may reach only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token.
- **verified token**: a token in `Authorization` that gets neither HTTP 401 nor `TOKEN_KEYS_UNAVAILABLE`.
- **target tenant**: the tenant that a request names in `<where a request names its tenant>`.

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token when its `realm_access.roles` claim holds
  `ROLE_M2M`. Any other realm token in `Authorization` is not an M2M token.
- **R2** (`verify`). Every service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose verified token is not an M2M token gets HTTP 403 with `CALLER_TENANT_MISMATCH`
  when its target tenant differs from the token's `tenant-id` claim, or when the token has no `tenant-id` claim. A
  request whose verified token is an M2M token never gets `CALLER_TENANT_MISMATCH`, whichever tenant it targets.

### Justification

Keycloak already puts realm roles into `realm_access.roles`. To mark a client as an M2M caller, an administrator grants
it a role in the realm, and token-gate needs no list of its own (R1).

Two checks limit which service account tokens token-gate accepts: the subject-prefix check of ADR-0004 R3 and the
namespace allowlist of ADR-0004 R5. The meeting judged that these checks make every service account token safe to treat
as an M2M token (R2). The meeting also relied on the audience that example/platform ADR-0012 R3 sets. That rule covers
only the service account tokens that platform services request, and no rule of token-gate checks the audience of a
token. So the audience limits no token that token-gate accepts until O2 is settled.

A token that is not an M2M token belongs to one tenant, and its `tenant-id` claim names that tenant. R3 keeps such a
token to that tenant, and lets an M2M caller act for any tenant.

### Alternatives considered

The meeting notes record no rejected option.

## Consequences

Negative:

- Every service account in a namespace that the topology file lists can reach every tenant (R2, R3). Adding a namespace
  to the topology file therefore gives this reach to every workload in that namespace.
- A realm token without `ROLE_M2M` and without a `tenant-id` claim reaches no tenant (R3).

## Open points

- **O1.** Where does a request name its target tenant: a header, a path segment, or another place? The notes do not say.
  `example-architect` decides. Affects R3.
- **O2.** example/platform ADR-0012 R3 gives the audience `netcracker` only to the service account tokens that platform
  services request, and token-gate checks no audience. So a service account token from any workload in a listed
  namespace is an M2M token, whatever its audience. The answers under consideration: (a) R2 covers only a service
  account token whose `aud` claim holds `netcracker`; (b) R2 stays as written, and the Justification drops the audience.
  `example-architect` decides. Affects R2.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Two open points block acceptance.

- **O1, where a request names its tenant.** R3 needs to know where the target tenant comes from: a header, a path
  segment, or somewhere else. The notes don't say. Where does a request name it?
- **O2, the audience argument.** The notes say example/platform ADR-0012 R3 gives every service account token the
  audience `netcracker`. That rule only covers tokens that platform services request, and token-gate never checks
  `aud`. As written, a token from any workload in a listed namespace becomes an M2M token and can reach every tenant,
  whatever its audience. Should R2 require `aud` to hold `netcracker`, or should R2 stay as it is and the audience come
  out of the reasoning?

What I left out of the rules, and why:

- **The `legacy` mode line.** The notes say a service account token gets `TOKEN_ISSUER_UNKNOWN` in `legacy` mode. That
  already follows from ADR-0004 R1 (no provider of service account tokens in `legacy`) together with ADR-0003 R4 (an
  unknown issuer gets 401). A rule here would state the same requirement a second time. So in `legacy` mode, only realm
  tokens with `ROLE_M2M` are M2M tokens.
- **"A token that is not M2M never reaches another tenant."** This is the same requirement as the first sentence of R3,
  so it has no rule of its own.

Other choices to confirm:

- R3 applies only to a token that passed verification, so a bad token still gets 401 or the response for unavailable
  keys before any tenant check runs.
- R3 refuses a non-M2M token that has no `tenant-id` claim. That's how I read "only the tenant of its own `tenant-id`
  claim".
- I tagged R3 `verify` because no code exists yet. If the tenant check will live in `internal/server`, the tag should be
  `server`.
- I don't have the titles or file names of ADR-0004 and example/platform ADR-0012. They're placeholders under
  **Related ADRs** and need filling in before merge.

## Request 2

### File: docs/adr/0007-http-401-for-a-token-that-fails-verification.md

````markdown
# Answer a token that fails verification with HTTP 401 and the code of the failed check, before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1.

### Related ADRs

- [ADR-0004: <title of ADR-0004>](0004-<slug>.md)
- [ADR-0005: <title of ADR-0005>](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. The checks run in `verify` and
`keys`, and each check that names a code gives that code to a token that fails it.

## Decision

We will answer a request whose token in `Authorization` fails verification with HTTP 401 and the code of a failed
check, before policy evaluation. A token that gets `TOKEN_KEYS_UNAVAILABLE` is the exception.

### Terms

- **check**: a test that `verify` or `keys` applies to a token in `Authorization`.
- **fails verification**: a token in `Authorization` fails verification when it fails at least one check.

### Rules

#### Failed verification

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of
  a check that the token failed, and policy evaluation does not run for that request. While ADR-0005 R2 binds, R1 does
  not apply to a request whose token gets `TOKEN_KEYS_UNAVAILABLE`.

### Justification

A token that failed a check never reaches policy evaluation, and the code tells the client and the operator which check
refused the token (R1). A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response for unavailable keys of ADR-0005
R2 instead, so that the client retries (R1).

### Alternatives considered

- **A1. Answer `TOKEN_KEYS_UNAVAILABLE` with HTTP 401, like any other failed check.** The client would treat its token
  as bad and would not retry. ADR-0005 R2 rules out this answer, and R1 leaves that case to it.

## Consequences

Negative:

- A check that fails for a reason a retry could fix, other than unavailable keys, gets HTTP 401 like any other failed
  check (R1). Giving such a check another response takes an exception in a record of its own.

## Open points

- **O1.** ADR-0004 R5 accepts a service account token only from a namespace that the topology file lists, and names no
  code for a token it refuses. R1 then has no code to return in that case. The answer under consideration: a code that
  `example-architect` names, which this record gives to that case in a rule of its own. `example-architect` decides.
  Affects R1.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. One open point blocks acceptance:

- **O1, the namespace code.** As ADR-0004 R5 is stated, it refuses a service account token from a namespace that the
  topology file doesn't list, but it names no code. R1 needs a code for that case. Which code should that refusal
  return?

How the draft handles the rest:

- **The exception for unavailable keys.** It sits inside R1 and points at ADR-0005 R2 without repeating its status or
  header. It only holds while ADR-0005 R2 binds. ADR-0005 stays as it is.
- **Overlap with existing rules.** ADR-0003 R4 and ADR-0004 R3 already give 401 with their own codes. R1 agrees with
  both, so neither needs replacing.
- **A token that fails several checks.** R1 accepts the code of any check the token failed. Which code wins is left to
  the code. If the meeting wants a fixed order, tell me and I'll add it to R1.
- **Layer tags.** R1 carries both `verify` and `server`. `verify` produces the code, and I assumed `server` sets the
  status and stops policy evaluation. If one component does both, R1 should carry only that layer.
- **Placeholders.** I don't have the titles or file names of ADR-0004 and ADR-0005. They're placeholders under
  **Related ADRs** and need filling in before merge.
