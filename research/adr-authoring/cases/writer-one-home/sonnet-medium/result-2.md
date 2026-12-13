## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat realm tokens with `ROLE_M2M` and all service account tokens as M2M tokens, and let only M2M tokens name any tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0004](0004-<slug>.md)
- example/platform ADR-0012

## Context

A request to token-gate carries a token in `Authorization`, and token-gate checks the token before policy evaluation.
Two kinds of token reach it: a realm token, which Keycloak signs for a realm, and a service account token, which the
Kubernetes API server signs for a service account. Callers that act for the platform rather than for a user (M2M
callers) need to reach more than one tenant. Other callers need to reach only their own.

A service account token must have a `sub` that starts with `system:serviceaccount:`, and it is accepted only from a
namespace that the topology file lists (ADR-0004 R3 and R5). example/platform ADR-0012 requires every service account
token that a platform service requests to carry the audience `netcracker`.

## Decision

We will treat a realm token with the role `ROLE_M2M` and every service account token as an M2M token. An M2M token may
name any tenant, and a token that is not an M2M token may reach only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **verified token**: a token in `Authorization` that no check of `verify` or `keys` has refused.
- **M2M token**: a verified token that R1 or R2 makes an M2M token.
- **requested tenant**: the tenant that a request asks to reach, taken from `<source of the requested tenant>`.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A verified realm token is an M2M token where, and only where, its `realm_access.roles` holds
  `ROLE_M2M`.
- **R2** (`verify`). A verified service account token is an M2M token.

#### Tenant access

- **R3** (`verify`). A verified token that is not an M2M token gets HTTP 403 with `CALLER_TENANT_MISMATCH` where the
  requested tenant differs from the tenant of its `tenant-id` claim, or where it has no `tenant-id` claim. A request
  whose token is an M2M token gets `CALLER_TENANT_MISMATCH` for no requested tenant.

### Justification

A service account token can safely be an M2M token because token-gate refuses one whose subject is not a service
account and accepts one only from a listed namespace (R2). The platform also fixes the audience of the service account
tokens that its services request. A realm token needs an explicit `ROLE_M2M` to name any tenant, so a realm token
without it stays within its own tenant (R1, R3). Because R3 limits every other token to its own tenant, the tokens that
R1 and R2 name are the only ones that reach another tenant.

## Consequences

Negative:

- Every service account token from a listed namespace may name any tenant (R2, R3). The protection rests on the checks
  that ADR-0004 R3 and R5 state, and on O3.

## Open points

- **O1.** Where does a request name its tenant (a header, a path segment, or a claim)? `<source of the requested
  tenant>` in Terms stays open until `@example-architect` answers. It affects R3.
- **O2.** The rule assumes that a verified token that is not an M2M token and has no `tenant-id` claim reaches no tenant,
  so it gets `CALLER_TENANT_MISMATCH`. The alternative is that it passes for every tenant. `@example-architect`
  decides. It affects R3.
- **O3.** Does token-gate check that a service account token carries the audience `netcracker`? The platform rule binds
  the services that request tokens, and no rule here binds token-gate to check it. The answers are to rely on the
  platform, or to add a rule of `verify` that requires the audience. `@example-architect` decides. It affects R2.
````

### Message to the user

I wrote the record as `Proposed`, owned by `example-architect`. Please confirm the owner and name any other approvers. Three open points block acceptance: where a request names its tenant (O1), what a non-M2M token with no `tenant-id` claim gets (O2), and whether token-gate checks the audience (O3).

- **Placeholders:** `<source of the requested tenant>` in Terms, and the link `0004-<slug>.md` in Related ADRs. I had no record titles or filenames. The platform's ADR-0012 has no link because I had no URL. Please fill these in.
- **Audience:** the notes call a service account token safe partly because of the audience `netcracker`. As the facts state it, that rule binds the services that request tokens. I found no rule that makes token-gate check the audience, so I asked in O3 and did not claim a check.
- **Legacy mode:** I left out the sentence that a service account token gets `TOKEN_ISSUER_UNKNOWN` in the mode `legacy`. ADR-0003 R4 and ADR-0004 R1 already decide it, and a second rule would only restate them.
- **Alternatives considered:** the notes name no rejected design, so I left that section out instead of inventing one.
- **Layer:** I tagged all three rules `verify`. If the tenant check lives in `server`, R3 needs that tag too.
- **Conflicts:** I could only see the rules you quoted. Please check ADR-0001 to ADR-0006 for rules on tenant access that R3 would contradict. If a realm token without `ROLE_M2M` could name other tenants before, R3 changes that answer. I can then add a Negative entry and name the test.

## Request 2

### File: docs/adr/0007-verification-failure-response.md

````markdown
# Answer a token in `Authorization` that fails verification with HTTP 401 and the code of the failed check, before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0003](0003-<slug>.md)
- [ADR-0005](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Some records already give a
specific answer to a specific failed check. A token whose keys are unavailable gets the code `TOKEN_KEYS_UNAVAILABLE`
(ADR-0003 R9), and its request gets a response that tells the client to retry (ADR-0005 R2). No record states the
answer for a failed check in general, or says what happens to the request after the check fails.

## Decision

We will answer a token in `Authorization` that fails verification with HTTP 401 and the code of the check that failed,
and we will not run policy evaluation for its request. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response of
ADR-0005 R2 instead, so that the client retries.

### Terms

- **verification code**: a code that starts with `TOKEN_`, which a check of a token in `Authorization` gives to the
  token. O1 asks whether this extent is right.
- **fails verification**: a token in `Authorization` fails verification when a check gives it a verification code.

### Rules

#### Response to a failed check

- **R1** (`verify`). A token in `Authorization` that fails verification gets HTTP 401 with the verification code of
  the check that failed. A token in `Authorization` that gets `TOKEN_KEYS_UNAVAILABLE` gets the unavailable-keys
  response of ADR-0005 R2 instead of HTTP 401.

#### Order

- **R2** (`server`). A request whose token in `Authorization` fails verification does not reach policy evaluation.

### Justification

A token that fails a check will fail it again on a retry, so the client gets a 401 with the code of the check (R1). A
token whose keys are unavailable may pass once the keys load, so the client gets the response that tells it to retry
(R1). Policy evaluation then only sees requests whose token passed verification (R2).

### Alternatives considered

- **A1. Answer every failed check with HTTP 401, `TOKEN_KEYS_UNAVAILABLE` included.** Rejected by R1: the client would
  take a failure that may clear for a failure of its token, and would not retry.

## Consequences

Positive:

- A client tells from the status whether to retry: a 401 reports a token that failed a check, and the response of
  ADR-0005 R2 reports keys that may come back.

## Open points

- **O1.** The term **verification code** assumes that every check of verification gives a code that starts with
  `TOKEN_`. The namespace check of ADR-0004 R5 states no code, and other checks may give a code with another prefix.
  The answers under consideration are to keep the prefix test, or to list the checks. `@example-architect` decides. It
  affects R1 and R2.
````

### Message to the user

I wrote the record as `Proposed`, owned by `example-architect`. Please confirm the owner and name any other approvers. One open point blocks acceptance (O1): which checks count as verification. I assumed that a check counts when it gives a code that starts with `TOKEN_`. That fits `TOKEN_ISSUER_UNKNOWN`, `TOKEN_SUBJECT_INVALID`, and `TOKEN_KEYS_UNAVAILABLE`. I did not know whether the namespace refusal of ADR-0004 R5 has a code.

- **Placeholders:** the links `0003-<slug>.md` and `0005-<slug>.md` in Related ADRs. I had no record titles or filenames. Please fill them in.
- **Layer:** I tagged R2 `server`, assuming that `server` calls policy evaluation. Please correct the tag if another layer does.
- **Keys unavailable:** the notes give such a request the response of ADR-0005 R2 instead of a 401. I read R2 to include it too, so a request whose keys are unavailable also does not reach policy evaluation. Please confirm.
- **No rule changes:** the existing 401 results of ADR-0003 R4 and ADR-0004 R3 are cases of R1, so I replaced no rule. ADR-0005 R2 wins for the keys-unavailable case, and R1 points at it.
