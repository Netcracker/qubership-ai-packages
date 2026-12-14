## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat realm tokens with `ROLE_M2M` and service account tokens as M2M tokens, and hold every other token to its own tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R4.

### Related ADRs

- [ADR-0003: <title of ADR-0003>](<file name of ADR-0003>)
- [ADR-0004: <title of ADR-0004>](<file name of ADR-0004>)
- [example/platform ADR-0012: <title of example/platform ADR-0012>](<link to example/platform ADR-0012>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. It accepts realm tokens, which
Keycloak signs for a realm, and service account tokens, which the Kubernetes API server signs for a service account.

Some callers are services that act for every tenant. Other callers act for one tenant, which their token names in its
`tenant-id` claim. Keycloak puts the realm roles of a token into its `realm_access.roles` claim. The Kubernetes API
server puts no realm roles into the tokens it signs.

## Decision

We will treat a verified realm token whose `realm_access.roles` holds `ROLE_M2M`, and every verified service account
token, as an M2M token that may name any tenant. We will refuse a verified token that is not an M2M token for every
tenant other than the one in its `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **verified token**: a token in `Authorization` that passes every check that ADR-0003 and ADR-0004 state.
- **M2M token**: a verified token that R1 or R2 makes an M2M token. No other token is an M2M token.
- **requested tenant**: the tenant that a request names in `<where a request names its tenant>`.

### Rules

#### M2M tokens

- **R1** (`verify`). A verified realm token is an M2M token where its `realm_access.roles` claim holds `ROLE_M2M`.
- **R2** (`verify`). Every verified service account token is an M2M token.

#### Tenants

- **R3** (`verify`). A request whose verified token in `Authorization` is not an M2M token gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` where the requested tenant differs from the value of the token's `tenant-id` claim, or where
  the token has no `tenant-id` claim.
- **R4** (`verify`). A request whose verified token in `Authorization` is an M2M token never gets
  `CALLER_TENANT_MISMATCH`, whatever its requested tenant.

### Implementation notes

Adds no requirement. Decide once, right after verification, whether the token is an M2M token, and let the tenant check
read that result.

### Justification

A service that acts for every tenant needs one token that reaches all of them. A token that acts for one tenant must
never reach another (R3, R4). The role `ROLE_M2M` marks the realm tokens of such services (R1).

Service account tokens carry no realm roles, so the mark of R1 cannot apply to them. R2 relies on three other rules about
service account tokens: the subject check of ADR-0004 R3, the namespace check of ADR-0004 R5, and the audience rule of
example/platform ADR-0012 R3. O1 asks whether the audience rule covers every service account token that token-gate
accepts.

### Alternatives considered

- **A1. Make a service account token an M2M token only where a claim marks it, as `ROLE_M2M` marks a realm token.**
  Rejected by R2: the Kubernetes API server puts no such claim into the tokens it signs.

## Consequences

Negative:

- A workload in a namespace that the topology file lists can name any tenant with its service account token (R2, R4).
  Adding a namespace to the topology file gives its workloads access to every tenant.
- Granting `ROLE_M2M` to a Keycloak client gives its realm tokens access to every tenant (R1, R4).

## Open points

- **O1.** R2 relies on the audience rule of example/platform ADR-0012 R3. That rule covers only the tokens that services
  of the platform request, and no rule that this record cites makes `verify` check the audience of a service account
  token. A service account token with another audience, from a namespace that the topology file lists, is still an M2M
  token under R2. Answers: (a) a rule of ADR-0003 or ADR-0004 already requires the audience `netcracker`, and the
  Justification cites it; (b) R2 makes a service account token an M2M token only where its `aud` claim holds
  `netcracker`; (c) R2 stays as written, and **Negative** names the cost. Decides: `example-architect`. Affects R2.
- **O2.** Where does a request name its tenant, and what does a request that names no tenant get? The term **requested
  tenant** holds a placeholder until this is answered. Decides: `example-architect`. Affects R3 and R4.
- **O3.** R3 assumes that a token that is not an M2M token and has no `tenant-id` claim gets HTTP 403 with
  `CALLER_TENANT_MISMATCH`. Answers: keep R3 as written, or give that token another response, such as HTTP 401 with its
  own code. Decides: `example-architect`. Affects R3.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It can't be accepted until O1, O2, and O3 are closed.

I left one note out of the rules: in the mode `legacy`, a service account token gets `TOKEN_ISSUER_UNKNOWN`. ADR-0004 R1 (which providers each mode allows) and ADR-0003 R4 (unknown issuers) already decide that case, so a rule here would only repeat them.

Questions:

1. **Audience (O1).** Does token-gate check that the `aud` of a service account token holds `netcracker`? The safety argument for R2 depends on it. example/platform ADR-0012 R3 covers only the tokens that platform services request. If ADR-0003 or ADR-0004 already has an audience rule, which rule is it? If not, should R2 require the audience?
2. **Requested tenant (O2).** Where does a request name its tenant (a header, a path segment, or something else)? What does a request get if it names no tenant?
3. **Token without `tenant-id` (O3).** Should a token that isn't M2M and has no `tenant-id` claim get HTTP 403 with `CALLER_TENANT_MISMATCH`, as R3 assumes?
4. **Owner and approvers.** Is `example-architect` the owner? Should anyone else approve, such as the platform team, since R2 relies on their ADR-0012?
5. **Placeholders.** Please give me the titles and file names of ADR-0003 and ADR-0004, and the link to example/platform ADR-0012.
6. **Terms.** If ADR-0003 or ADR-0004 already defines "realm token" or "service account token", I'll replace my definitions with pointers to that record.
7. **Layers.** I tagged R3 and R4 `verify` without seeing the code. If the tenant check lives in `internal/server`, I'll tag them `server`.
8. **Alternatives.** The notes named no rejected alternatives, so I wrote A1 myself. Which alternatives did the meeting discuss?

## Request 2

### File: docs/adr/0007-respond-to-failed-token-verification-with-401.md

````markdown
# Answer a token that fails verification with HTTP 401 and the code of the failed check, before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0003: <title of ADR-0003>](<file name of ADR-0003>): this record adds R1, the response to a token that fails a
  check of ADR-0003.
- [ADR-0004: <title of ADR-0004>](<file name of ADR-0004>): this record adds R1, the response to a token that fails a
  check of ADR-0004, and R2, the code of the namespace check of ADR-0004 R5.
- [ADR-0005: <title of ADR-0005>](<file name of ADR-0005>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Each check is stated by a rule
of ADR-0003 or ADR-0004. Some of those rules name the response and the code that a failing token gets. Others name
neither, such as the namespace check of ADR-0004 R5. ADR-0005 R2 governs the response to unavailable keys.

## Decision

We will answer a token in `Authorization` that fails verification with HTTP 401 and the code of the failed check, before
policy evaluation. The exception is a token whose provider has no keys.

### Terms

- **verification check**: a check that `verify` or `keys` applies to a token in `Authorization`.
- **fails verification**: a token in `Authorization` fails verification where it fails at least one verification check.

### Rules

#### Response to a token that fails verification

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code
  of a verification check that the token fails, and policy evaluation does not run for the request. R1 does not apply to
  a token that gets `TOKEN_KEYS_UNAVAILABLE` while ADR-0005 R2, on the response to unavailable keys, binds the change.

#### Codes

- **R2** (`verify`). A service account token that the namespace check of ADR-0004 R5 refuses gets the code
  `<code for an unlisted namespace>`.

### Implementation notes

Adds no requirement. Let each verification check in `verify` and `keys` return its code. Let `server` map every code
other than `TOKEN_KEYS_UNAVAILABLE` to HTTP 401 before it calls policy evaluation.

### Justification

Policy evaluation sees only tokens that passed every verification check (R1). The code tells the client and the
operator which check refused the token, so every check needs a code, the namespace check included (R1, R2).

A token gets `TOKEN_KEYS_UNAVAILABLE` because token-gate has no keys for its provider yet, and the same token can pass a
later request. R1 therefore leaves that token to the response to unavailable keys of ADR-0005 R2, which makes the client
retry.

### Alternatives considered

- **A1. Answer a token that gets `TOKEN_KEYS_UNAVAILABLE` with HTTP 401 too.** A client would treat an outage of the
  keys as a bad token and stop retrying.
- **A2. Pass a token that fails verification to policy evaluation and let the policy refuse it.** Rejected by R1: a
  policy that leaves out the check would admit the token.

## Consequences

Negative:

- Clients can match each code that R1 and R2 return, so renaming a code changes a published interface.

Follow-ups:

- Once this record is accepted, add a line under **Related ADRs** of ADR-0003 that names R1, and a line under **Related
  ADRs** of ADR-0004 that names R1 and R2.

## Open points

- **O1.** Which code does a service account token get when the namespace check of ADR-0004 R5 refuses it? R2 holds a
  placeholder, and the notes name no candidate. Decides: `example-architect`. Affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. O1 blocks acceptance.

ADR-0003, ADR-0004, and ADR-0005 are accepted, so they stay as they are. This record adds R1 to ADR-0003 and ADR-0004, and R2 to ADR-0004. Each of those two records gains a line under **Related ADRs** once ADR-0007 is accepted.

R1 overlaps with ADR-0003 R4 (unknown issuer) and ADR-0004 R3 (invalid subject), but it gives the same response, so they need no exception. ADR-0005 R2 decides `TOKEN_KEYS_UNAVAILABLE` differently and wins. The exception for it sits in R1, as the notes say.

Questions:

1. **Code for the namespace check (O1).** ADR-0004 R5 names no code. Which code should a service account token from a namespace missing from the topology file get?
2. **Other checks without a code.** Does any other check in ADR-0003 or ADR-0004 lack a code? The repository facts I have show only R3, R4, R5, and R9. Any such check needs a code too, as R2 gives one to the namespace check.
3. **Several failed checks.** If a token fails two checks, R1 allows the code of either one. Should a fixed order decide which code the client gets?
4. **Owner and approvers.** Is `example-architect` the owner, and should anyone else approve?
5. **Placeholders.** Please give me the titles and file names of ADR-0003, ADR-0004, and ADR-0005.
6. **Layers.** I tagged R1 `verify` and `server`, and R2 `verify`, without seeing the code. If the HTTP mapping is entirely in `internal/server`, I'll retag R1.
