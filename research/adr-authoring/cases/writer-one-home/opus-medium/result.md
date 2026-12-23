## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-name-any-tenant.md

````markdown
# Let only M2M tokens name any tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: `<title>`](0004-<title>.md)
- [example/platform ADR-0012: `<title>`](<link>)

## Context

Services call token-gate on behalf of many tenants, while other callers belong to one tenant. The token in
`Authorization` is either a realm token or a service account token, and the two carry different claims. A realm token
can carry roles and a `tenant-id` claim. Kubernetes puts neither into a service account token.

## Decision

We will let a request name any tenant when its token is an M2M token, and hold every other token to the tenant of its
own `tenant-id` claim. A realm token with the role `ROLE_M2M` and every service account token are M2M tokens.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a realm token or a service account token that R1 or R2 classifies as M2M.
- **requested tenant**: the tenant that a request names in `<tenant source>`.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token when its `realm_access.roles` claim holds
  `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). Every service account token in `Authorization` is an M2M token.

#### Which tenants a token reaches

- **R3** (`server`). A request whose token in `Authorization` is an M2M token may have any requested tenant, and never
  gets `CALLER_TENANT_MISMATCH`.
- **R4** (`server`). A request whose token in `Authorization` passes verification and is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH`, unless its requested tenant is the value of the token's `tenant-id` claim.

### Justification

A realm issues tokens to many kinds of callers, so a realm token needs an explicit role to count as M2M (R1). A service
account token needs no such marker, because it identifies a workload. The checks on its subject (ADR-0004 R3) and on its
namespace (ADR-0004 R5) limit which workloads can use one (R2).

An M2M caller works for many tenants, so one tenant claim cannot describe its access (R3). For any other caller, the
`tenant-id` claim is signed with the token, so the caller cannot change it to reach another tenant (R4).

### Alternatives considered

- **A1. Compare the requested tenant with the `tenant-id` claim for service account tokens too.** Rejected by R2 and
  R3: Kubernetes puts no `tenant-id` claim into a service account token, so the token would reach no tenant.

## Consequences

Negative:

- A leaked M2M token gives access to the requests of every tenant, subject to policy evaluation (R3). In return, a
  service needs one token instead of one per tenant.
- Granting `ROLE_M2M` in Keycloak lets the holder name any tenant (R1). Adding a namespace to the list that
  ADR-0004 R5 uses does the same for every service account in that namespace (R2). Both changes need the review that
  access to all tenants deserves.

## Open points

- **O1.** Which part of a request names the requested tenant, and what does a request that names no tenant get when its
  token is not an M2M token? The source could be a request header or a part of the path. R4 assumes that a request
  without a requested tenant is refused; the other answer is to use the tenant of the `tenant-id` claim.
  @example-architect decides. Affects R3 and R4.
- **O2.** Must token-gate check the audience of a service account token before the token counts as an M2M token? The
  meeting relied on the audience of example/platform ADR-0012 R3, but that rule covers the tokens that services of the
  platform request, and does not make token-gate check a token it receives. The answers are to accept any audience, as
  R2 assumes, or to add a rule that refuses a token with another audience. @example-architect decides. Affects R2.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It has four rules: which tokens are M2M (ADR-0007 R1 and ADR-0007 R2) and which tenants a token may name (ADR-0007 R3 and ADR-0007 R4).

**One safety argument in the notes does not hold as written.** example/platform ADR-0012 R3 covers the tokens that services of the platform request. It does not make token-gate refuse a service account token with a different audience, and none of the rules I was given does. The checks of ADR-0004 R3 and ADR-0004 R5 do support the decision, so the Justification cites only those.

Questions for @example-architect, which block acceptance:

1. Should token-gate check the audience of a service account token, or does an existing rule already do so? (ADR-0007 O2)
2. Where does a request name its tenant: a header, the path, or somewhere else? The record has the placeholder `<tenant source>`. (ADR-0007 O1)
3. What should a request that names no tenant get when its token is not M2M? I assumed HTTP 403 with `CALLER_TENANT_MISMATCH`. (ADR-0007 O1)

Under ADR-0007 R4, a token that is not M2M and has no `tenant-id` claim reaches no tenant. Tell me if that is not intended.

I left two statements from the notes out of the rules:

- **A service account token in the mode `legacy` gets `TOKEN_ISSUER_UNKNOWN`.** This already follows from ADR-0004 R1 and ADR-0003 R4, so a new rule would only repeat them.
- **A token that is not M2M never reaches another tenant.** ADR-0007 R4 already covers this.

Please check these before merging:

- **Links:** fill in the titles and links under **Related ADRs**, which I did not have.
- **Terms:** if an existing record already defines "realm token" or "service account token", replace my definition with a pointer to it.
- **Layers:** I chose `verify` and `server` from the reading guide without seeing the code.
- **Reasoning:** the notes give no rejected alternatives or costs. ADR-0007 A1, the reasons for ADR-0007 R1, ADR-0007 R3, and ADR-0007 R4, and the Consequences are my inferences.

## Request 2

### File: docs/adr/0007-answer-401-when-a-token-fails-verification.md

````markdown
# Answer HTTP 401 before policy evaluation when a token fails verification, unless its keys are unavailable

## Status

Proposed

### Related ADRs

- [ADR-0005: `<title>`](0005-<title>.md)

## Context

token-gate checks the token of each request before policy evaluation. Verification consists of several checks, and a
token can fail for two kinds of reasons. Either the token itself is not acceptable, and sending it again gives the same
result, or token-gate has no keys to check it with, and a later attempt can succeed.

## Decision

We will answer a request whose token in `Authorization` fails verification with HTTP 401 and the code of the failed
check, before policy evaluation. A token whose keys are unavailable is the one exception.

### Terms

- **fails verification**: a token fails verification when one of the checks that token-gate runs on it ends with an
  error code, `TOKEN_KEYS_UNAVAILABLE` included. A request with no token in `Authorization` has no token that fails
  verification.

### Rules

#### Response to a failed verification

- **R1** (`server`). A request whose token in `Authorization` fails verification gets HTTP 401 before policy evaluation,
  with the code of the check that failed. While ADR-0005 R2 binds, a request whose token in `Authorization` gets
  `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead.

### Justification

Refusing the request before policy evaluation means that policies work only with claims from a verified token. The code
of the failed check shows the caller what to fix (R1).

Missing keys say nothing about whether the token is valid. The exception lets the client retry with the same token
instead of treating it as refused (R1).

### Alternatives considered

- **A1. Answer HTTP 401 for every failed verification, `TOKEN_KEYS_UNAVAILABLE` included.** Rejected by R1: the client
  would treat a token that may be valid as refused, and would have no signal to retry.

## Consequences

Negative:

- The code shows an unauthenticated caller which check refused the token (R1). In return, the owner of a misconfigured
  client can find the cause from the response.
- A client has to handle two kinds of failure: a refused token, and a token that token-gate cannot check yet (R1).
````

### Message to the user

I drafted ADR-0007 as `Proposed`, with one rule, ADR-0007 R1. The `TOKEN_KEYS_UNAVAILABLE` exception is part of that rule and points at ADR-0005 R2 for the response, so the status and the header stay defined in one place. No accepted record needs a change. The record has no open points, so it can be accepted once the team signs off.

Two questions for @example-architect:

1. What should a request with no token in `Authorization` get? The notes cover only a token that fails verification, so ADR-0007 R1 leaves this case out.
2. Which code does a service account token from an unlisted namespace get? ADR-0004 R5 names none, and ADR-0007 R1 requires the code of the failed check. If no other record names it, that code needs a decision of its own.

Please check these before merging:

- **Link:** fill in the title and filename of ADR-0005 under **Related ADRs**, which I did not have.
- **Layer:** I tagged the rule `server`, as ADR-0005 R2 is, without seeing the code.
- **Reasoning:** the notes give only one reason, that the client retries. The other reasons, ADR-0007 A1, and the Consequences are my inferences.
