## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat realm tokens with the role `ROLE_M2M` and all service account tokens as M2M tokens, and let only M2M tokens name any tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0003: <title>](0003-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](<link to ADR-0012 in example/platform>)

## Context

token-gate checks the token of each request before policy evaluation. It accepts two kinds of token in `Authorization`.
Keycloak signs a realm token for a realm. The Kubernetes API server signs a service account token for a service account.
The setting `M2M_AUTH_MODE` takes `legacy` or `k8s`.

Some callers are machines that act for many tenants, and other callers act for one tenant. The service has to tell the
two apart from the token alone.

## Decision

We will treat a realm token that holds the role `ROLE_M2M`, and every service account token, as an M2M token. An M2M
token may name any tenant, and any other token may reach only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token. No other token is one.
- **requested tenant**: the tenant that a request names in `<where the request names its tenant>` (O2).

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token is an M2M token where `realm_access.roles` holds `ROLE_M2M`, and is not an M2M token
  otherwise.
- **R2** (`verify`). A service account token is an M2M token.

#### Access to a tenant

- **R3** (`verify`). A request whose token in `Authorization` passes verification, is not an M2M token, and names a
  requested tenant other than the value of its own `tenant-id` claim gets HTTP 403 with `CALLER_TENANT_MISMATCH`. A token
  without a `tenant-id` claim has no tenant of its own (O3). A request whose token is an M2M token never gets
  `CALLER_TENANT_MISMATCH`.

### Justification

A service account token can be an M2M token without further proof of its caller, because the subject check of ADR-0004
R3 refuses a token whose `sub` is not a service account, the namespace check of ADR-0004 R5 accepts it only from a
namespace that the topology file lists, and the audience rule of example/platform ADR-0012 R3 gives every such token
that a platform service requests the audience `netcracker` (R2). The audience part of this reason holds only for tokens
that platform services request, and O1 asks whether token-gate has to check it.

A role in the token lets a realm administrator decide which realm callers act across tenants, without a change to
token-gate (R1). Limiting every other token to its own tenant keeps a caller that holds no M2M role from reading or
writing the data of another tenant (R3).

### Alternatives considered

- **A1. Let any token that passes verification name any tenant.** Rejected by R3: a token of a single tenant would reach
  the data of every other tenant.

## Consequences

Positive:

- A realm administrator grants or removes cross-tenant access by assigning `ROLE_M2M`, with no change to token-gate.

Negative:

- Every service account token from a listed namespace may name any tenant (R2, R3). Its safety rests on the namespace
  check and on the audience of the tokens that platform services request.
- In the mode `legacy`, R2 never applies: the providers file holds no provider of service account tokens there, so a
  service account token gets the unknown-issuer result of ADR-0003 R4.

## Open points

- **O1.** Does token-gate have to reject a service account token whose audience is not `netcracker`? The safety
  argument for R2 rests on that audience, and no rule of token-gate checks it. Answers: add a rule that requires the
  audience, or accept the namespace check alone. The architect decides. It affects R2.
- **O2.** Where does a request name its tenant, such as a path segment, a header, or a body field? The architect or the
  API owner decides. It affects R3 and the term **requested tenant**.
- **O3.** Assumption: a non-M2M token without a `tenant-id` claim reaches no tenant, so any requested tenant gets
  `CALLER_TENANT_MISMATCH`. The alternative is to refuse such a token with another code. The architect decides. It
  affects R3.
````

### Message to the user

The record is `Proposed`. Three open points block acceptance:

- **O1:** The notes call a service account token safe because ADR-0012 R3 of example/platform gives it the audience `netcracker`. No rule of token-gate checks that audience. Any service account token from a listed namespace is therefore M2M, whether or not a platform service requested it. Should token-gate require the audience?
- **O2:** The notes don't say where a request names its tenant. R3 holds a visible placeholder for it.
- **O3:** I assumed a token with no `tenant-id` claim reaches no tenant.

Questions and assumptions:

- **Owner:** I set the owner to `example-architect`, who made the decision. Please confirm or give another account.
- **Layer:** I tagged all three rules `verify`. Say so if the tenant check lives in `server`.
- **Links:** I don't know the file names or titles of ADR-0003, ADR-0004, and example/platform ADR-0012. They are placeholders under **Related ADRs**. Please fill them in.

Not written as rules:

- **Legacy mode:** The note that `legacy` mode gives a service account token `TOKEN_ISSUER_UNKNOWN` follows from ADR-0003 R4 and ADR-0004 R1, so it would only restate them. It appears once, under **Negative**.
- **Non-M2M tokens:** "A token that is not M2M never reaches another tenant" is the same requirement as the first sentence of R3, so it is part of R3.

I left out **Confirmation** because I know of no test for these rules yet. I did not touch the README guide, because the layers already cover these rules.

## Request 2

### File: docs/adr/0007-token-verification-failure-response.md

````markdown
# Answer a token that fails verification with HTTP 401 and the code of the failed check, before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0003: <title>](0003-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)
- [ADR-0005: <title>](0005-<slug>.md)

## Context

token-gate checks the token of each request before policy evaluation. Each check of a token has its own rule for the
response, so the response to a check that a later record adds depends on that record. A client that receives a failure
has to tell a token it must replace from a failure it can retry.

## Decision

We will answer a request whose token in `Authorization` fails a verification check with HTTP 401 and the code of the
failed check, and we will not evaluate policy for it. A token whose keys are unavailable gets the retry response instead,
so that the client retries.

### Terms

- **verification check**: a check of the `verify` or `keys` layer that decides whether a token in `Authorization` is
  valid, such as a check of its issuer, its subject, or its keys. A check of what the request may do belongs to policy
  evaluation and is not a verification check.

### Rules

#### Response to a failed token

- **R1** (`verify`). A request whose token in `Authorization` fails a verification check gets HTTP 401 with the code of
  the check that failed. The exception is a token that gets `TOKEN_KEYS_UNAVAILABLE`: its request gets the retry
  response of ADR-0005 R2 for unavailable keys.
- **R2** (`server`). Policy evaluation does not run for a request whose token in `Authorization` fails a verification
  check, including a token that gets `TOKEN_KEYS_UNAVAILABLE` (O1).

### Justification

A request that carries a token that failed verification has no trusted caller, so policy has nothing to evaluate (R2).
The 401 and the code tell the client which check failed (R1). R1 extends to every verification check the 401 results that
ADR-0003 R4 and ADR-0004 R3 give to two of them, so that a check added later does not need its own decision about the
status.

A token whose keys are unavailable fails because of the service, not because of the token. The client retries it
(R1, exception).

### Alternatives considered

- **A1. Answer a token whose keys are unavailable with HTTP 401 like any other failed token.** Rejected by the exception
  of R1: the client would treat a temporary failure as a token it must replace, and would not retry.
- **A2. Evaluate policy for a token that fails verification, and deny the request there.** Rejected by R2: policy would
  run on a token that no check has trusted.

## Consequences

Positive:

- A client can tell a token it must replace (401) from a failure it can retry, from the status alone.

Negative:

- A check added later has to define its own code, because R1 returns the code of the failed check and no other.

## Open points

- **O1.** Assumption: no policy evaluation runs for a token that gets `TOKEN_KEYS_UNAVAILABLE`, although that request
  gets the retry response and not the 401. The alternative is that R2 covers only the 401 case. The architect decides.
  It affects R2.
- **O2.** Which code does a request get when its token fails more than one verification check? Answers: the first
  failed check in a fixed order that a rule states, or any one of them at the implementer's choice. The architect
  decides. It affects R1.
````

### Message to the user

The record is `Proposed`. Two open points block acceptance:

- **O1:** The notes say the keys-unavailable token gets the response of ADR-0005 R2 "instead" of the 401. They don't say whether policy evaluation also stays off for that token. I assumed it does.
- **O2:** The notes don't say which code wins when a token fails several checks. Say if you want a fixed order.

Questions and assumptions:

- **Owner:** I set the owner to `example-architect`. Please confirm or give another account.
- **Layers:** I tagged R1 `verify`, matching the 401 rules of ADR-0003 R4 and ADR-0004 R3, and R2 `server`. Say so if policy evaluation is called from another layer.
- **Links:** I don't know the file names or titles of ADR-0003, ADR-0004, and ADR-0005. They are placeholders under **Related ADRs**. Please fill them in.

Overlap and precedence:

- **Overlap with older rules:** R1 overlaps with the 401 results that ADR-0003 R4 and ADR-0004 R3 already give for their own checks. Those records are accepted and stay as they are. They don't conflict with R1, so I added no exception to them. R1's new part is every other verification check, such as the namespace check of ADR-0004 R5, plus the general statement.
- **No conflict with ADR-0005 R2:** The exception inside R1 already yields to ADR-0005 R2, so the two rules don't conflict.

I left out **Confirmation** because I know of no test for these rules yet. I did not touch the README guide, because the layers already cover these rules.
