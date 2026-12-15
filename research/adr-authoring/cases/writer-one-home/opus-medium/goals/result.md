## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat realm tokens with `ROLE_M2M` and service account tokens as M2M tokens, and keep every other token in its own tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0003: <title of ADR-0003>](0003-<slug>.md)
- [ADR-0004: <title of ADR-0004>](0004-<slug>.md)
- [example/platform ADR-0012: <title of ADR-0012>](<link to example/platform ADR-0012>)

## Context

token-gate verifies two kinds of token in `Authorization`: realm tokens and service account tokens. Some callers are
services that act for more than one tenant. Until this record, no rule decided which tenant a request with a verified
token may name.

## Decision

We will treat a realm token that holds the role `ROLE_M2M` and every service account token as M2M tokens. A request
with an M2M token may name any tenant, and a request with any other token may name only the tenant of the token's
`tenant-id` claim.

### Terms

- **realm token**: a token in `Authorization` that Keycloak signs for a realm.
- **service account token**: a token in `Authorization` that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that passes verification and that R1 or R2 makes an M2M token. No other
  token is an M2M token.
- **named tenant**: the tenant that a request names in `<where a request names its tenant>`.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token that passes verification is an M2M token when its claim `realm_access.roles` holds
  `ROLE_M2M`. A realm token whose `realm_access.roles` does not hold `ROLE_M2M`, or that has no such claim, is not an
  M2M token.
- **R2** (`verify`). A service account token that passes verification is an M2M token.

#### Which tenant a request may name

- **R3** (`verify`). A request whose token in `Authorization` passes verification and is not an M2M token gets HTTP
  403 with `CALLER_TENANT_MISMATCH`, before policy evaluation, when its named tenant differs from the token's
  `tenant-id` claim or the token has no `tenant-id` claim. No other request whose token in `Authorization` passes
  verification gets `CALLER_TENANT_MISMATCH`. That includes a request with an M2M token, whatever its named tenant is.

### Justification

R1 reads the classification of a realm token from a claim of the verified token, so token-gate needs no list of M2M
clients of its own.

The meeting held R2 to be safe because three rules limit which service account tokens pass verification or exist: the
subject prefix of ADR-0004 R3, the namespace list of ADR-0004 R5, and the audience of the service account tokens that
the platform's services request, from example/platform ADR-0012 R3. token-gate checks the first two. The third binds the
platform's services, not token-gate, and O3 asks whether R2 should depend on it.

R3 keeps a token that is not an M2M token inside the tenant of its own `tenant-id` claim, and lets an M2M token reach
every tenant.

### Alternatives considered

- **A1. Let policy evaluation decide whether a token that is not an M2M token reaches a tenant other than its own.**
  Rejected by R3: the meeting decided that such a token never reaches another tenant.

## Consequences

Negative:

- Every service account token that passes verification reaches every tenant (R2, R3). Inside token-gate, the namespace
  list of ADR-0004 R5 is then the only setting that decides which workloads get access to every tenant.
- In the mode `legacy` of `M2M_AUTH_MODE`, a service account token fails verification, because of the providers that
  ADR-0004 R1 allows in that mode and the issuer check of ADR-0003 R4. M2M access in that mode needs a realm token that
  R1 makes an M2M token.

## Open points

- **O1.** Where does a request name its tenant, and what does a request that names no tenant get? R3 holds the
  placeholder `<where a request names its tenant>`. The notes name no candidate. The architect, `example-architect`,
  decides. Affects R3.
- **O2.** What does a request get when its token is not an M2M token and has no `tenant-id` claim? R3 assumes HTTP 403
  with `CALLER_TENANT_MISMATCH`. The other answer under consideration is HTTP 401 with a code of verification. The
  architect decides. Affects R3.
- **O3.** Is every service account token an M2M token, or only one whose `aud` holds `netcracker`? example/platform
  ADR-0012 R3 covers only the service account tokens that a service of the platform requests. A token that Kubernetes
  mounts by default, or that another workload in a listed namespace requests, can carry another audience. The answers
  under consideration: (a) R2 as written; (b) R2 limited to a service account token whose `aud` holds `netcracker`,
  where any other service account token is not an M2M token. The architect decides. Affects R2 and R3.
````

### Message to the user

I added `docs/adr/0007-m2m-tokens-and-tenant-access.md` with the status `Proposed`. Open points O1 to O3 block acceptance.

**What I left out or merged**

- **The `legacy` sentence has no rule of its own.** In `legacy` a service account token gets `TOKEN_ISSUER_UNKNOWN`, but that already follows from ADR-0004 R1 and ADR-0003 R4, so a rule for it would only repeat them. I moved the point to **Negative**, where it explains what M2M access needs in that mode.
- **"A token that is not M2M never reaches another tenant" went into R3.** It repeats the 403 rule, so it's now the sentence in R3 that says no other verified request gets `CALLER_TENANT_MISMATCH`.

**The audience reasoning doesn't hold as stated.** The notes say ADR-0012 R3 gives every service account token the audience `netcracker`. In fact, it covers only the tokens that a platform service requests. A default-mounted token, or one requested by another workload in a listed namespace, can carry a different audience. Nothing in token-gate's rules checks `aud`, so R2 makes those tokens M2M too. O3 asks @example-architect whether R2 should require `netcracker` in `aud`.

**Questions for you or the architect**

1. Where does a request name its tenant, and what happens when it names none? (O1)
2. What does a non-M2M token with no `tenant-id` claim get? R3 assumes 403. (O2)
3. Do ADR-0003 or ADR-0004 already define "realm token" and "service account token"? If they do, I'll replace my definitions with pointers to them.
4. Which alternatives did the meeting weigh? The notes name none, so the only one I wrote, A1, comes from R3 itself.

**What needs checking before merge**

- I don't have the titles or filenames of ADR-0003, ADR-0004, or example/platform ADR-0012. The links under **Related ADRs** are placeholders to fill in.
- I tagged all three rules `verify` without seeing the code. If the tenant check will live in `internal/server`, R3 should carry `server` instead.

## Request 2

### File: docs/adr/0007-answer-failed-token-verification-with-http-401.md

````markdown
# Answer a token in `Authorization` that fails verification with HTTP 401 and the code of the failed check

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0004: <title of ADR-0004>](0004-<slug>.md)
- [ADR-0005: <title of ADR-0005>](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Some rules of verification
state the response for their check, and others do not. The namespace check of ADR-0004 R5 states neither a status nor
a code.

## Decision

We will answer a request whose token in `Authorization` fails verification with HTTP 401 and the code of the failed
check, before policy evaluation. The exception is a token that gets `TOKEN_KEYS_UNAVAILABLE`, which keeps the response
of ADR-0005 R2 so that the client retries.

### Terms

- **verification**: every check that token-gate runs on a token in `Authorization` before policy evaluation.
- **code of a check**: the code, such as `TOKEN_ISSUER_UNKNOWN`, that a token gets when it fails the check.

### Rules

#### The response to a failed check

- **R1** (`server`). A request whose token in `Authorization` fails verification does not reach policy evaluation, and
  gets HTTP 401 with the code of a check that the token failed. While ADR-0005 R2 binds, a request whose token gets
  `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead of HTTP 401.

#### Codes of checks

- **R2** (`verify`). A service account token in `Authorization` from a namespace that the topology file does not list
  gets the code `<code for an unlisted namespace>`.

### Justification

R1 keeps policy evaluation to tokens that passed verification, and the code lets the client see which check refused its
token. The exception in R1 keeps the response of ADR-0005 R2 for a key outage, so that the client retries rather than
treating its token as rejected. R1 needs a code for every check, and R2 gives one to the namespace check of ADR-0004 R5.

### Alternatives considered

- **A1. Pass a request whose token failed verification to policy evaluation, and let the policy decide.** Rejected by
  R1.
- **A2. Answer `TOKEN_KEYS_UNAVAILABLE` with HTTP 401, like every other failed check.** Rejected by the exception in
  R1: a client does not retry after HTTP 401.

## Consequences

Negative:

- The codes in the HTTP 401 responses become part of token-gate's published interface (R1). A client may match them,
  so renaming a code breaks that client.

## Open points

- **O1.** Which code does a service account token from a namespace that the topology file does not list get? R2 holds
  the placeholder `<code for an unlisted namespace>`. The notes name no candidate. The architect, `example-architect`,
  decides. Affects R2, and R1 for that check.
````

### Message to the user

I added `docs/adr/0007-answer-failed-token-verification-with-http-401.md` with the status `Proposed`. Open point O1 blocks acceptance.

**Rules beyond the notes**

- **R2 adds a code.** R1 needs a code for every failed check, but ADR-0004 R5 (namespace not listed) names none. R2 gives that check the placeholder `<code for an unlisted namespace>`. O1 asks @example-architect for the real code. Can you check ADR-0003 and ADR-0004 for other checks that name no code? Each one needs a code the same way.
- **R1 handles tokens that fail more than one check.** The notes say "the code of the check that failed". R1 lets the response carry the code of any check the token failed. If the architect wants a specific one, such as the first check in order, R1 needs that added.

**No change to the accepted records**

- ADR-0003 R4 and ADR-0004 R3 already give HTTP 401 with their codes. R1 agrees with both, so neither needs replacing.
- `TOKEN_KEYS_UNAVAILABLE` is covered by an exception inside R1 that points at ADR-0005 R2. ADR-0005 stays as it is.

**Questions for you or the architect**

1. Can the architect confirm the reasons in **Justification**? The notes give a reason only for the `TOKEN_KEYS_UNAVAILABLE` exception. The other reasons are my reading of the decision.
2. Which code does a token from an unlisted namespace get? (O1)

**What needs checking before merge**

- The links to ADR-0004 and ADR-0005 are placeholders, because I don't have their titles or filenames.
- I tagged R1 `server` and R2 `verify` without seeing the code. Please check them against `internal/server` and `internal/verify`.
