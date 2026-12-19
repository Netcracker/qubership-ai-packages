## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Let an M2M token name any tenant and limit every other token to the tenant of its own claim

## Status

Proposed

### Owner

<GitHub account of the owner, to be given>

### Participants and approvers

- Architect, `example-architect`: approves R1 to R4.

### Related ADRs

- [ADR-0003: title TBD](0003-TBD.md)
- [ADR-0004: title TBD](0004-TBD.md)
- [example/platform ADR-0012: title TBD](https://github.com/example/platform)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Two kinds of token can pass
that check: a realm token and a service account token. A realm token lists its roles in `realm_access.roles`. A
service account token comes from the Kubernetes API server, and platform services request it with the audience
`netcracker` (example/platform ADR-0012 R3).

## Decision

We will treat a realm token that holds the role `ROLE_M2M`, and every service account token, as an M2M token. An M2M
token may name any tenant, and every other token may name only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token. No other token is one.
- **requested tenant**: the tenant that a request names in `<where a request names its tenant, TBD>` (O1).

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` that passes verification is an M2M token where
  `realm_access.roles` holds `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). A service account token in `Authorization` that passes verification is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose token in `Authorization` is an M2M token may name any tenant: the request never
  gets `CALLER_TENANT_MISMATCH`.
- **R4** (`verify`). A request whose token in `Authorization` passes verification and is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH`, and is not passed to policy evaluation, where its requested tenant differs from the
  value of the `tenant-id` claim of the token, or where the token has no `tenant-id` claim (O2).

### Implementation notes

Adds no requirement. In the mode `legacy`, a service account token is refused earlier with the unknown-issuer error of
ADR-0003 R4, because the providers file of that mode holds no provider of service account tokens (ADR-0004 R1). R2
therefore needs no code that depends on `M2M_AUTH_MODE`.

### Justification

A service account token is safe to treat as an M2M token (R2) for these reasons:

- Verification refuses a token whose subject does not have the prefix of a service account (ADR-0004 R3).
- Verification accepts the token only from a namespace that the topology file lists (ADR-0004 R5).
- Platform services request the token with the audience `netcracker` (example/platform ADR-0012 R3). O3 asks whether
  token-gate must check that audience.

A realm token reaches every tenant only through a role that the realm assigns (R1, R3). Every other token stays within
the tenant of its own claim, so a caller that is not a machine caller cannot reach another tenant (R4).

### Alternatives considered

- **A1. Limit a service account token to the tenant of its own `tenant-id` claim, as any non-M2M token.** Rejected by
  R2 and R3: the architect judged a service account token safe to treat as an M2M token for the reasons in the
  Justification.

## Consequences

Negative:

- A service account token from a namespace that the topology file lists may name any tenant (R2, R3). The namespace
  list then limits tenant access as well as admission.
- A realm token with the role `ROLE_M2M` may name any tenant (R1, R3), so a realm administrator who assigns that role
  grants access to every tenant.

## Open points

- **O1.** Where does a request name its tenant, such as a path segment or a header? The architect decides. It affects
  the term **requested tenant**, R3, and R4.
- **O2.** The rules assume that a token that is not an M2M token and has no `tenant-id` claim gets
  `CALLER_TENANT_MISMATCH` for every tenant. The alternative is another error code or no tenant access at all. The
  architect decides. It affects R4.
- **O3.** Must `verify` refuse a service account token whose audience is not `netcracker`? The notes cite
  example/platform ADR-0012 R3, which binds the requests of platform services and not the tokens that token-gate
  receives. Answers: add a rule that `verify` checks the audience, or accept the Justification as it stands. The
  architect decides. It affects R2.
````

### Message to the user

I wrote the record as `Proposed`. It has three open points, so it cannot be accepted yet:

- **O1:** the notes do not say where a request names its tenant. The term has a visible placeholder.
- **O2:** I assumed that a non-M2M token with no `tenant-id` claim gets `CALLER_TENANT_MISMATCH`.
- **O3:** ADR-0012 R3 of example/platform says that every token a platform service requests carries the audience `netcracker`. It does not say that every token reaching token-gate does. No rule here checks the audience. The notes treat the audience as a safeguard, so should `verify` check it?

What I need from you:

- **Owner:** who should be the owner? I left the field as a placeholder.
- **Links and titles:** I did not know the file names and titles of ADR-0003, ADR-0004, and example/platform ADR-0012, so they read `TBD`. Please fill them in.
- **Layer tags:** I tagged all rules `verify`, reading ADR-0003 R4 as the model. Tell me if the tenant check belongs in `server`.
- **Upgrade behavior:** I could not tell whether existing installations behave differently after this change. If they do, the record needs a rule and a Negative entry for it.

Choices I made:

- **No rule for `legacy` mode:** `TOKEN_ISSUER_UNKNOWN` for a service account token in `legacy` mode already follows from ADR-0003 R4 and ADR-0004 R1. A rule would only repeat them, so it appears as an implementation note.
- **A1:** the notes named no rejected design. A1 is the objection that the notes answer, so please confirm or delete it.
- **Date:** on acceptance, add the `Date` heading.
- **Existing records:** the records `0001` to `0006` stay as they are.

## Request 2

### File: docs/adr/0007-refuse-failed-token-before-policy-evaluation.md

````markdown
# Refuse a token that fails verification with HTTP 401 before policy evaluation, except where its keys are unavailable

## Status

Proposed

### Owner

<GitHub account of the owner, to be given>

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0005: title TBD](0005-TBD.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Each check that refuses a
token gives it an error code, such as `TOKEN_ISSUER_UNKNOWN` or `TOKEN_SUBJECT_INVALID`. The code
`TOKEN_KEYS_UNAVAILABLE` differs from the others: it depends on whether the service holds the keys of the provider,
and no change to the token fixes it.

## Decision

We will answer a request whose token in `Authorization` fails verification with HTTP 401 and the code of the failed
check, before policy evaluation. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead,
so that the client retries.

### Terms

- **verification failure**: the outcome where a check of the `verify` or `keys` layer refuses a token in
  `Authorization` and gives it an error code. A refusal that has no error code is not one (O1).

### Rules

#### Refusing a token

- **R1** (`server`). A request whose token in `Authorization` has a verification failure is not passed to policy
  evaluation.
- **R2** (`verify`). A request whose token in `Authorization` has a verification failure gets HTTP 401 with the code
  of the failed check. Exception: where the code is `TOKEN_KEYS_UNAVAILABLE`, the request gets the response that
  ADR-0005 R2 states, and this rule does not apply (O2).

### Justification

A token that fails verification gives policy evaluation no identity to decide on, so no such request reaches it (R1).
The code in the 401 response lets the client see which check failed (R2). A client cannot fix the failure of
`TOKEN_KEYS_UNAVAILABLE` by changing the token, and a later request may succeed. The retry response of ADR-0005 R2
therefore replaces the 401 for that code (R2).

### Alternatives considered

- **A1. Answer every verification failure with HTTP 401, including `TOKEN_KEYS_UNAVAILABLE`.** Rejected by the
  exception in R2: the client would take a temporary failure for a refusal of its token and would not retry.

## Consequences

Positive:

- A client can tell a refusal that it must not repeat (401) from a failure that it may retry (the response of
  ADR-0005 R2).

Negative:

- A request that carries a token can get a failure status that is not 401 (R2), so a client must handle both.

## Open points

- **O1.** ADR-0004 R5 gives no error code to a service account token from a namespace that the topology file does not
  list, so R1 and R2 do not cover that refusal. Answers: give that refusal a code `<code, TBD>` in a rule, or refuse it
  with HTTP 401 without a code. The architect decides. It affects the term **verification failure** and R2.
- **O2.** A token can fail more than one check. Which code does the 401 carry? Answers: the code of the check that
  `verify` runs first, or the code of the first check in an order that a rule fixes. The architect decides. It
  affects R2.
````

### Message to the user

I wrote the record as `Proposed`, with two open points that block acceptance:

- **O1:** ADR-0004 R5 gives no error code for a refusal on a namespace that the topology file does not list. R2 says "the code of the failed check", so it cannot cover that refusal until it has a code.
- **O2:** the notes do not say which code applies when a token fails more than one check.

What I need from you:

- **Owner:** who should be the owner? I left the field as a placeholder.
- **ADR-0005 link:** the link and title read `TBD`, because I do not know the file name and title of ADR-0005.
- **Layer tags:** I tagged R1 `server` and R2 `verify`, following ADR-0003 R4 and ADR-0005 R2. Please check that this matches the code.

Choices I made:

- **R1 added:** I split out "not passed to policy evaluation" as R1, so that it also covers `TOKEN_KEYS_UNAVAILABLE`. The notes imply this but do not state it.
- **No supersession:** ADR-0003 R4 and ADR-0004 R3 already give 401 for their own cases, and R2 agrees with them. R2 conflicts with nothing, so I replaced no rule. ADR-0005 R2 is the winning rule for `TOKEN_KEYS_UNAVAILABLE`, and the exception sits in R2.
- **Missing token:** the record covers only a token that is present in `Authorization`. A missing or unreadable header is outside it.
- **Date:** on acceptance, add the `Date` heading.
- **Existing records:** the records `0001` to `0006` stay as they are.
