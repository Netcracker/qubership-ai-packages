## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-reach.md

````markdown
# Treat realm tokens with `ROLE_M2M` and all service account tokens as M2M tokens, and let only M2M tokens name any tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: <title of ADR-0004>](<0004-file-name>.md)
- [example/platform ADR-0012: <title of ADR-0012>](<link to the record in example/platform>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. It accepts two kinds of
token. Keycloak signs a realm token for a realm, and the Kubernetes API server signs a service account token for a
service account. A realm token carries its roles in `realm_access.roles` and its tenant in the `tenant-id` claim.

A request names a tenant. token-gate has to decide which tokens may name any tenant and which may name only their own.

## Decision

We will treat a realm token that holds `ROLE_M2M` and every service account token as an M2M token. An M2M token may
name any tenant, and any other token may name only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token.
- **requested tenant**: the tenant that a request names, taken from `<source of the requested tenant>` (O1).

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token is an M2M token where its `realm_access.roles` claim holds `ROLE_M2M`. A realm token
  whose `realm_access.roles` claim lacks `ROLE_M2M`, or that has no such claim, is not an M2M token.
- **R2** (`verify`). A service account token that passes verification is an M2M token.

#### Tenant reach

- **R3** (`verify`). A request whose token in `Authorization` is not an M2M token, and whose requested tenant differs
  from the value of that token's `tenant-id` claim, gets HTTP 403 with `CALLER_TENANT_MISMATCH`. A request whose token
  in `Authorization` is an M2M token is not refused for its requested tenant.

### Justification

R3 keeps a token that is not an M2M token inside its own tenant, and R1 makes `ROLE_M2M` the only way for a realm token
to leave it.

R2 gives the same reach to every service account token. Three checks limit which service account tokens get that far.
The subject check of ADR-0004 refuses a token whose `sub` is not that of a service account. The namespace check of
ADR-0004 accepts a token only from a namespace that the topology file lists. The audience rule of example/platform
ADR-0012 sets the audience of the service account tokens that platform services request. That audience rule binds the
services that request the tokens, not token-gate, so O3 asks whether `verify` must check the audience as well.

### Alternatives considered

- **A1. Let a token that is not an M2M token name another tenant.** Rejected by R3: a token that is not an M2M token
  never reaches a tenant other than its own.

## Consequences

Negative:

- A realm token that holds `ROLE_M2M` reaches every tenant, so whoever can grant that role in Keycloak controls
  cross-tenant access (R1).
- A service account token from any namespace that the topology file lists reaches every tenant, so adding a namespace
  to that file grants it every tenant (R2).
- A request whose token is not an M2M token and that names another tenant gets HTTP 403 (R3).

## Open points

- **O1.** The notes do not say how a request names its tenant (path, header, or another field). @example-architect
  decides. It affects the term requested tenant and R3.
- **O2.** The notes do not cover a token that is not an M2M token and has no `tenant-id` claim. R3 assumes that such a
  token differs from every requested tenant and gets the 403. The alternative is another response for that token.
  @example-architect decides. It affects R3.
- **O3.** Whether `verify` must require the audience that example/platform ADR-0012 sets of a service account token,
  and refuse a token without it. If it must, a new rule gives the refusal and its code, and R2 limits itself to tokens
  with that audience. If it need not, R2 stands as written. @example-architect decides. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Three open points block acceptance (O1 to O3).

- **O1:** the notes do not say how a request names its tenant. R3 holds a visible placeholder until you answer.
- **O2:** the notes do not cover a non-M2M token that has no `tenant-id` claim. I assumed it gets the 403.
- **O3:** the notes say ADR-0012 R3 gives every service account token the audience `netcracker`. As written, it only governs what platform services request. Nothing I was given makes `verify` check the audience. So I did not claim that the audience makes R2 safe. Should `verify` require the audience?

What I changed or left out:

- **Legacy mode:** I left out "in `legacy` a service account token gets `TOKEN_ISSUER_UNKNOWN`". ADR-0003 R4 and ADR-0004 R1 already produce that result, so a rule would state it twice. R2 covers only a token that passes verification.
- **Layer tags:** I tagged R1 to R3 `verify` without seeing the code. Please correct the tags if the 403 comes from `server`.
- **Related ADRs:** the links hold placeholders because I don't know the file names or the example/platform link.
- **Owner and Participants:** I left out both headings. If your records carry them, tell me the accounts. @example-architect is the likely approver.
- **Alternatives:** the notes list none, so A1 is the only one. It comes straight from the decision.
- **Behavior change:** R3 makes a non-M2M token that names another tenant get 403. Do callers do that today? If they do, the upgrade needs a note.
- **Trailers:** code changes for R1 to R3 end with `Implements:` trailers.

## Request 2

### File: docs/adr/0007-reject-failed-tokens-before-policy-evaluation.md

````markdown
# Reject a token that fails verification with HTTP 401 and the code of the failed check, before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: <title of ADR-0005>](<0005-file-name>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. The checks of a token sit in
several records, and each names its own result and code. A client has to tell a token that the service refuses from a
token that the service cannot check yet.

## Decision

We will answer a token in `Authorization` that fails verification with HTTP 401 and the code of the check that failed,
before policy evaluation. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response that ADR-0005 sets for it, so
that the client retries.

### Terms

- **verification**: every check that a rule of a record under `docs/adr/` requires of a token in `Authorization`
  before policy evaluation. A token fails verification when one of these checks refuses it.

### Rules

#### Failed verification

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification does not reach policy
  evaluation, and gets HTTP 401 with the code of the check that failed. Where the token gets
  `TOKEN_KEYS_UNAVAILABLE`, the request gets the response that ADR-0005 sets for that code instead of the 401.
- **R2** (`verify`). Where more than one check refuses a token in `Authorization`, the code of the first check in
  `<order of the checks>` (O2) is the code that the request gets.

### Justification

A code that names the failed check lets a client and an operator find the check that refused the token (R1). A token
that gets `TOKEN_KEYS_UNAVAILABLE` is refused because token-gate cannot check it, not because the token is invalid.
The response of ADR-0005 lets the client retry, and a 401 would not (R1).

### Alternatives considered

- **A1. Answer every failed token with HTTP 401, `TOKEN_KEYS_UNAVAILABLE` included.** Rejected by R1: a client would
  take a temporary lack of keys for an invalid token and would not retry.

## Consequences

Positive:

- A client tells a refused token from an outage by the status: 401 for a token that failed a check, and the response
  of ADR-0005 for a token that cannot be checked yet.

Negative:

- The caller learns which check refused its token, because the response carries the code of that check (R1). In
  return, the caller and the operator can find the cause without reading logs.

## Open points

- **O1.** The namespace check of ADR-0004 names no code for a service account token from a namespace that the topology
  file does not list, so R1 has no code to return for it. Answers: reuse an existing code, or name a new one in this
  record. @example-architect decides. It affects R1.
- **O2.** The notes do not say which code a token gets when it fails more than one check. R2 assumes that the checks run
  in a fixed order and the first refusal decides. @example-architect decides the order. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Two open points block acceptance.

- **O1:** the namespace check of ADR-0004 R5, as I have it, names no code. R1 needs a code for that failure. Which code should it return?
- **O2:** the notes do not say which code a token gets when it fails more than one check. R2 assumes a fixed order, with the first failing check deciding. R2 holds a placeholder for that order.

What I changed or left out:

- **Existing rules:** ADR-0003 R4 and ADR-0004 R3 already give 401 with a code for their own checks. R1 does not restate them. It adds the general case, the order before policy evaluation, and the exception.
- **Exception:** the 503 itself stays in ADR-0005 R2, so R1 only points at it. ADR-0005 stays as it is.
- **No Authorization header:** a request without a token in `Authorization` is outside the notes, so no rule covers it.
- **Related ADRs:** the link holds a placeholder because I don't know the file name.
- **Owner and Participants:** I left out both headings. If your records carry them, tell me the accounts.
- **Alternatives:** the notes give one reason, so that the client retries. A1 is the only alternative.
- **Layer tags:** I tagged R1 `verify` and `server` without seeing the code. Please correct them if the code differs.
- **Trailers:** code changes for R1 and R2 end with `Implements:` trailers.
