## Request 1

### File: docs/adr/0007-m2m-tokens-reach-any-tenant.md

````markdown
# Let an M2M token reach any tenant, and every other token only the tenant of its `tenant-id` claim

## Status

Proposed

### Related ADRs

- [ADR-0003: <title of ADR-0003>](0003-<slug>.md)
- [ADR-0004: <title of ADR-0004>](0004-<slug>.md)
- [example/platform ADR-0012: <title of example/platform ADR-0012>](<link to the record in example/platform>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Some callers are users, and
the token of a user belongs to one tenant, which its `tenant-id` claim names. Other callers are services that act for
many tenants. Keycloak issues tokens to both kinds of caller. The Kubernetes API server issues tokens to service
accounts, and ADR-0004 decides in which mode of `M2M_AUTH_MODE` token-gate accepts them. No record of this repository
decides which tenants a token may reach.

## Decision

We will treat every service account token, and every realm token that holds the role `ROLE_M2M`, as an M2M token. An
M2M token may reach any tenant, and every other token may reach only the tenant that its `tenant-id` claim names.

### Terms

- **realm token**: a token in `Authorization` that Keycloak signs for a realm.
- **service account token**: a token in `Authorization` that the Kubernetes API server signs for a service account.
- **verified token**: a token in `Authorization` that passes every check that ADR-0003 and ADR-0004 make on a token. A
  token that gets `TOKEN_KEYS_UNAVAILABLE` is not a verified token.
- **M2M token**: a token in `Authorization` that R1 makes an M2M token.
- **requested tenant**: the tenant that a request names in `<where a request names its tenant>`.

### Rules

#### M2M tokens

- **R1** (`verify`). A token in `Authorization` is an M2M token where it is a service account token, or where it is a
  realm token whose claim `realm_access.roles` holds `ROLE_M2M`. No other token in `Authorization` is an M2M token.

#### Tenant access

- **R2** (`verify`). A request whose verified token is not an M2M token gets HTTP 403 with `CALLER_TENANT_MISMATCH`
  where the requested tenant differs from the tenant that the token's `tenant-id` claim names, and also where the token
  has no `tenant-id` claim. A request whose verified token is an M2M token never gets `CALLER_TENANT_MISMATCH`,
  whichever tenant it requests.

### Implementation notes

Adds no requirement. Classify the token once, after verification, and pass the result to the tenant check, so that R1
and R2 read the same answer.

### Justification

A service that acts for many tenants needs one token for all of them. R1 lets a Keycloak realm grant that to a client
through one role, and gives it to every service account token. A user's token stays within its own tenant (R2).

The architect judged R1 safe for service account tokens because token-gate refuses such a token in two other cases.
The first is a subject that does not name a service account (the subject format of ADR-0004 R3). The second is a
namespace that the topology file does not list (the namespaces of ADR-0004 R5). O2 asks about a third reason that the
meeting gave.

In the mode `legacy`, the service account branch of R1 never applies. The providers that this mode allows (ADR-0004 R1)
leave a service account token with an issuer that names no provider, and token-gate refuses such a token (the unknown
issuer of ADR-0003 R4) before the tenant check.

R2 applies only to a verified token, so a token that verification refuses keeps the response that verification gives
it.

### Alternatives considered

- **A1. Check a service account token against its `tenant-id` claim, like a realm token.** Rejected by R1: a Kubernetes
  service account token carries no `tenant-id` claim, so every request with one would get HTTP 403.

## Consequences

Negative:

- A role assignment in Keycloak becomes part of tenant isolation. A realm administrator who grants `ROLE_M2M` to a
  client gives that client access to every tenant (R1, R2).
- In the mode `k8s`, every service account in a namespace that the topology file lists reaches every tenant (R1, R2).
  Adding a namespace to the topology file therefore grants access to every tenant.
- A client whose token is not an M2M token needs a separate token for each tenant it calls (R2).

## Open points

- **O1.** Where a request names the tenant it requests: in a header, in a path segment, or somewhere else. The term
  **requested tenant** holds a placeholder until @example-architect decides. Affects R2.
- **O2.** The meeting gave example/platform ADR-0012 R3, about the audience of the service account tokens that a
  platform service requests, as a reason why R1 is safe. That reason holds only where token-gate checks the audience,
  and no rule of this repository that the meeting cited does so. The platform rule also covers only tokens that a
  service of the platform requests, not every service account token. There are two possible answers: (a) R1 makes a
  service account token an M2M token only where its `aud` claim holds `netcracker`; (b) R1 stays as written, and its
  safety rests on ADR-0004 R3 and R5 alone. @example-architect decides. Affects R1.
````

### Message to the user

I wrote `docs/adr/0007-m2m-tokens-reach-any-tenant.md` with the status `Proposed`. Two open points block acceptance:

- **O1:** how a request names its tenant. The term **requested tenant** keeps a placeholder until this is decided.
- **O2:** whether a service account token must carry the audience `netcracker`. The meeting relied on example/platform ADR-0012 R3, but token-gate does not check the audience under any rule the notes cite. That platform rule also covers only tokens that platform services request, not every service account token.

Changes from the notes:

- **No rule for "in the mode `legacy` a service account token gets `TOKEN_ISSUER_UNKNOWN`".** ADR-0004 R1 and ADR-0003 R4 already produce that result, so a rule here would only point at them. The Justification explains it instead.
- **"A token that is not M2M never reaches another tenant" is part of R2.** It repeats the 403 requirement, so it has no number of its own.
- **R2 covers a token that is not M2M and has no `tenant-id` claim.** That token gets 403 for every tenant. This follows from "never reaches another tenant", but please confirm it.
- **R2 applies only to verified tokens.** A forged or unverifiable token keeps the 401 or 503 that ADR-0003, ADR-0004, and ADR-0005 give it, rather than a 403.

Before merging:

- Fill in the titles and file names of ADR-0003 and ADR-0004 and the link to example/platform ADR-0012 under **Related ADRs**. I didn't have them and didn't want to guess.
- If ADR-0003 or ADR-0004 already defines "realm token" or "service account token", I'll replace my definitions with a pointer such as "as ADR-0004 defines it". Do they?

## Request 2

### File: docs/adr/0007-refuse-unverified-tokens-before-policy-evaluation.md

````markdown
# Refuse a token in `Authorization` that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003: <title of ADR-0003>](0003-<slug>.md)
- [ADR-0004: <title of ADR-0004>](0004-<slug>.md)
- [ADR-0005: <title of ADR-0005>](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. ADR-0003 and ADR-0004 name a
code for most of their checks on a token, and an HTTP status for some of them. ADR-0005 decides the response to a token
whose provider has no keys. No record decides the HTTP status for each of the other failed checks, or whether policy
evaluation runs for a token that fails a check.

## Decision

We will answer a token in `Authorization` that fails verification with HTTP 401 and the code of the failed check
before policy evaluation runs. A token that gets `TOKEN_KEYS_UNAVAILABLE` is the exception.

### Terms

- **verification**: the checks that rules tagged `verify` or `keys`, in any record of this repository, make on a token
  in `Authorization`.
- **code of a check**: the code, such as `TOKEN_ISSUER_UNKNOWN`, that the rule of a check names for a token that fails
  the check.

### Rules

#### Failed verification

- **R1** (`verify`, `server`). A token in `Authorization` that fails a check of verification, and does not get
  `TOKEN_KEYS_UNAVAILABLE`, gets HTTP 401 with the code of a check that it failed, and policy evaluation does not run
  for its request. The response to a token that gets `TOKEN_KEYS_UNAVAILABLE` is the one for unavailable keys in
  ADR-0005 R2.

### Justification

With R1, policy evaluation never receives the claims of a token that verification refused, so no policy has to handle
an unverified caller. The code of the failed check lets a client and an operator find which check refused the token
(R1).

A token that gets `TOKEN_KEYS_UNAVAILABLE` fails because of token-gate's own state, not because of the token. A client
retries the response for unavailable keys, and it does not retry a 401, so R1 leaves that token to ADR-0005 R2.

### Alternatives considered

- **A1. Pass the request to policy evaluation with an unverified caller, and let the policy refuse it.** Rejected by R1:
  every policy would then have to handle claims that verification refused.
- **A2. Answer `TOKEN_KEYS_UNAVAILABLE` with HTTP 401, like every other failed check.** Rejected by R1, which leaves
  that token to ADR-0005 R2: a client does not retry a 401, so a gap in key availability would fail requests that a
  retry would pass.

## Consequences

Negative:

- A client, including an attacker, learns from the code which check refused its token, such as whether its issuer
  names a known provider (R1). In return, a client can correct its token without an operator's help.

## Open points

- **O1.** ADR-0004 R5 names no code for a service account token from a namespace that the topology file does not list,
  so R1 requires a code that no rule defines. Any other check of verification whose rule names no code has the same
  problem. There are two possible answers: (a) a new record gives such a check a code, such as
  `<code for an unlisted namespace>`, and replaces ADR-0004 R5 in that respect; (b) R1 lets such a token get HTTP 401
  with no code. @example-architect decides. Affects R1.
- **O2.** R1 assumes that, for a token that fails several checks, the code of any one failed check meets the rule, and
  that the code may check in any order. The other answer is a fixed order of the checks, so that the first failed check
  in that order gives its code. @example-architect decides. Affects R1.
````

### Message to the user

I wrote `docs/adr/0007-refuse-unverified-tokens-before-policy-evaluation.md` with the status `Proposed`. Two open points block acceptance:

- **O1:** ADR-0004 R5 names no code for a service account token from an unlisted namespace, so R1's "the code of the check that failed" has no code to give for it. Should a new record give that check a code, or should such a token get 401 with no code?
- **O2:** which code a token gets when it fails several checks. I assumed any failed check's code is acceptable. Should there be a fixed order instead?

How R1 fits the existing records:

- **ADR-0003 R4 and ADR-0004 R3:** R1 overlaps them for their checks and requires the same 401 and code, so no accepted rule needs replacing.
- **ADR-0005 R2:** R1 leaves a token that gets `TOKEN_KEYS_UNAVAILABLE` to that rule, so the two don't conflict.
- **Policy evaluation for a `TOKEN_KEYS_UNAVAILABLE` token:** the notes don't say whether it is skipped too, so R1 leaves that to the code. Should it be skipped like the other failures?

Before merging, fill in the titles and file names of ADR-0003, ADR-0004, and ADR-0005 under **Related ADRs**. I didn't have them and didn't want to guess.
