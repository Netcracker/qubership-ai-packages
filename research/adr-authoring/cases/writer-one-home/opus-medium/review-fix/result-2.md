## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Let an M2M token act on any tenant, and keep every other token in the tenant of its `tenant-id` claim

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R4.

### Related ADRs

- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](<link to example/platform ADR-0012>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Two kinds of token reach it.
Keycloak signs realm tokens for a realm, and the Kubernetes API server signs service account tokens for a service
account. A request names the tenant it acts on, and a realm token carries a tenant in its `tenant-id` claim. Some
callers are services that act on several tenants, and others act on one tenant only.

## Decision

We will treat a realm token that holds the role `ROLE_M2M`, and every service account token, as M2M tokens. A request
with an M2M token may act on any tenant, and a request with any other token may act only on the tenant of its
`tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **verified token**: a token in `Authorization` that passes every check of `verify` and `keys`, so that the request
  gets none of their error codes.
- **M2M token**: a verified token that R1 or R2 makes an M2M token.
- **target tenant**: the tenant that a request names in `<tenant source>`.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A verified realm token is an M2M token where its `realm_access.roles` claim holds the value
  `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). Every verified service account token is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose verified token is not an M2M token gets HTTP 403 with `CALLER_TENANT_MISMATCH`
  where its target tenant differs from the token's `tenant-id` claim, or where the token has no `tenant-id` claim.
- **R4** (`verify`). A request whose verified token is an M2M token never gets `CALLER_TENANT_MISMATCH`, whatever its
  target tenant.

### Justification

A service account token needs no role to be an M2M token. The subject check of ADR-0004 R3 and the namespace list of
ADR-0004 R5 already limit which service accounts get a verified token (R2). The meeting notes also give the audience of
example/platform ADR-0012 R3 as a reason, and O3 asks whether token-gate relies on it.

A realm token becomes an M2M token only through `ROLE_M2M`. The realm administrators then decide, client by client,
which realm tokens act on every tenant (R1).

A service that acts on several tenants needs one token for all of them (R4). Every other verified token stays in the
tenant of its `tenant-id` claim, so a leaked token of that kind reaches one tenant at most (R3).

### Alternatives considered

The meeting notes record no rejected alternative.

## Consequences

Negative:

- A leaked M2M token reaches every tenant (R4). This covers every realm token of a client that holds `ROLE_M2M` (R1),
  and every verified service account token of a namespace that the topology file lists (R2). In return, a service that
  acts on several tenants needs no token per tenant.

## Open points

- **O1.** Where does a request name its target tenant: a header, a path segment, or a claim? The architect decides. It
  replaces `<tenant source>` in the term **target tenant**, and affects R3 and R4.
- **O2.** R3 assumes that a verified token that is not an M2M token, and has no `tenant-id` claim, gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` for every target tenant. The other answer is a separate result with its own code. The
  architect decides. It affects R3.
- **O3.** The notes count the audience of example/platform ADR-0012 R3 among the reasons that R2 is safe. That rule
  covers only the service account tokens that a service of the platform requests, and no rule of token-gate refuses a
  service account token whose `aud` lacks `netcracker`. So a token that a workload in a listed namespace requests with
  another audience still becomes an M2M token. The answers: add a rule under which `verify` refuses a service account
  token whose `aud` does not hold `netcracker`, with its HTTP status and code; or keep R2 as it stands and drop the
  audience from the reasons. The architect decides. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`, because three open points block acceptance:

- **O1:** the notes don't say where a request names its tenant. R3 and R4 hold the placeholder `<tenant source>` until someone decides.
- **O2:** the notes don't cover a token that isn't M2M and has no `tenant-id` claim. I assumed it gets 403 with `CALLER_TENANT_MISMATCH`.
- **O3:** the notes cite example/platform ADR-0012 R3 as one reason it's safe to treat service account tokens as M2M tokens. That rule doesn't support the claim as stated. It covers only the tokens that platform services request, and token-gate doesn't check `aud`. So it protects token-gate only if a new rule makes `verify` require the audience `netcracker`. Should I add that rule? If so, what HTTP status and code should a token without that audience get? Or should we drop the audience as a reason?

What I left out, and why:

- **The `legacy` mode note.** A service account token getting `TOKEN_ISSUER_UNKNOWN` in mode `legacy` already follows from two existing rules. ADR-0004 R1 keeps service account providers out of the providers file in that mode, and ADR-0003 R4 refuses a token whose `iss` matches no provider. A rule here would only repeat them. Because R1 to R4 apply only to verified tokens, they don't conflict with that result.
- **"A token that is not M2M never reaches another tenant."** R3 already says this, so it got no rule of its own.

Questions:

1. The notes give no rejected alternative, so **Alternatives considered** says that. What else did the meeting consider, and why did it lose?
2. Can a token that isn't M2M reach another tenant today? If it can, R3 changes what existing callers get. **Negative** should then name that case, and a rule should say what an existing installation gets on upgrade.
3. Do ADR-0003 or ADR-0004 already define "realm token" and "service account token"? If so, I'll replace my definitions with pointers to them.
4. What are the filenames and titles of ADR-0004 and example/platform ADR-0012? I left visible placeholders in the links instead of guessing. The filename `0007-m2m-tokens-and-tenant-access.md` is also my assumption about your naming pattern.

## Request 2

### File: docs/adr/0007-refuse-failed-tokens-before-policy-evaluation.md

````markdown
# Refuse a token in `Authorization` that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0005: <title>](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Each check in `verify` and
`keys` that a token can fail has a code, such as `TOKEN_ISSUER_UNKNOWN` or `TOKEN_KEYS_UNAVAILABLE`. The records decide
the response to a failed check one check at a time.

## Decision

We will stop a request whose token in `Authorization` fails verification before policy evaluation. The request gets HTTP
401 with the code of the failed check, unless the token gets `TOKEN_KEYS_UNAVAILABLE`.

### Terms

- **verification**: the checks that `verify` and `keys` run on a token in `Authorization`.
- **fails verification**: gets the code of at least one check of verification.

### Rules

#### Failed verification

- **R1** (`server`). Policy evaluation does not run for a request whose token in `Authorization` fails verification.
- **R2** (`server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of a check
  that the token failed. The exception is a request whose token gets `TOKEN_KEYS_UNAVAILABLE`.

### Justification

Policy evaluation then acts only on tokens that passed verification (R1). The code in the response tells the client
which check its token failed (R2). A token that gets `TOKEN_KEYS_UNAVAILABLE` gets no 401, because a 401 tells the client
that its token is bad. That token instead gets the response to unavailable keys of ADR-0005 R2, so that the client
retries (R2).

### Alternatives considered

The meeting notes record no rejected alternative.

## Consequences

Negative:

- The code in a 401 response tells any caller which check its token failed (R2). That includes a caller that probes
  token-gate with forged tokens. In return, a legitimate client can see why its token was refused.

## Open points

- **O1.** R2 assumes that a token which fails several checks gets the code of any one of them. The other answer is a
  fixed order of the checks, where the first check that fails gives the code. The architect decides. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. One open point blocks acceptance. **O1** asks which code a token gets when it fails more than one check. I assumed any one of its failed codes will do.

This record doesn't change any accepted record:

- **ADR-0003 R4 and ADR-0004 R3:** for their own checks, they already require the 401 and code that R2 requires.
- **ADR-0005 R2:** R2 leaves out tokens that get `TOKEN_KEYS_UNAVAILABLE`, so ADR-0005 R2 still decides the 503 response for them.

Questions:

1. ADR-0004 R5 limits service account tokens to the namespaces the topology file lists, but it states no result. Under R2, a token that fails that check gets HTTP 401 with the code of that check. Does that check have a code? If it doesn't, R2 can't be checked for that case. Is 401 the response you want there, or should it be 403?
2. R2 covers only a token that is present in `Authorization` and fails a check. What should a request with no token in `Authorization` get? Should this record decide that?
3. The 401 code tells a caller with a forged token which check it failed. I listed that under **Negative**. Did the meeting accept that cost?
4. The notes give no rejected alternative. What else did the meeting consider, and why did it lose?
5. What are the filename and title of ADR-0005? I left a visible placeholder in the link instead of guessing. The filename of the new record is also my assumption about your naming pattern.
