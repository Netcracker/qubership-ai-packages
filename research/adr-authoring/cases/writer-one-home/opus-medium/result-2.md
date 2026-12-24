## Request 1

### File: docs/adr/0007-tenant-access-of-m2m-tokens.md

````markdown
# Let M2M tokens name any tenant and confine every other token to its own tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: TITLE-TBD](0004-TBD.md)

## Context

Token-gate checks the token of each request before policy evaluation. A request names the tenant it works on.
Some callers are services that work across tenants, and other callers belong to one tenant.

Two kinds of tokens arrive in `Authorization`. Keycloak can put realm roles into the `realm_access.roles` claim of a
realm token and a tenant into its `tenant-id` claim. The Kubernetes API server puts neither claim into a service account
token, so the two kinds need separate criteria for machine-to-machine (M2M) access.

## Decision

We will treat every service account token, and every realm token with the role `ROLE_M2M`, as an M2M token. We will let
an M2M token name any tenant and confine every other token to the tenant of its `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that meets R1 or R2.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token if its `realm_access.roles` claim holds
  `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). Every service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose token in `Authorization` is an M2M token never gets `CALLER_TENANT_MISMATCH`,
  whichever tenant it names. A request whose token in `Authorization` passes verification and is not an M2M token gets
  HTTP 403 with `CALLER_TENANT_MISMATCH` if it names any tenant other than the one in the token's `tenant-id` claim. If
  that token has no `tenant-id` claim, the request gets the same response for every tenant it names.

### Justification

Keycloak states in the token itself which callers are services, so the role is enough to classify a realm token (R1).

A service account token needs no role because other checks already limit which of these tokens are accepted: the subject
check of ADR-0004 R3 and the namespace check of ADR-0004 R5. Access to every tenant therefore goes only to service
accounts that pass both checks (R2).

The `tenant-id` claim comes from the signed token, so a caller without M2M access cannot widen its own access by naming
another tenant in the request (R3).

### Alternatives considered

- **A1. Require `ROLE_M2M` in a service account token too.** Rejected by R2: the Kubernetes API server does not issue
  the `realm_access.roles` claim, so no service account token could qualify.
- **A2. Accept the tenant that the request names for every verified token, and leave tenant isolation to policies.**
  Rejected by R3: a policy that omits the tenant check would let a caller of one tenant reach another.

## Consequences

Negative:

- Every service account in a namespace that passes the check of ADR-0004 R5 can name any tenant (R2), so listing a
  namespace also grants its workloads access across tenants. In return, services need no Keycloak role.
- Whoever can assign `ROLE_M2M` in a realm can grant access to every tenant (R1).
- A caller that works in several tenants without an M2M token gets HTTP 403 outside the tenant of its claim (R3).
  This cost buys tenant isolation that does not depend on policies.

## Open points

- **O1.** What does a request get if its token passes verification, is not an M2M token, and has no `tenant-id` claim?
  R3 assumes HTTP 403 with `CALLER_TENANT_MISMATCH`. The alternative is a separate error code for the missing claim.
  @example-architect decides. Affects R3.
````

### Message to the user

I drafted ADR-0007 with the status `Proposed`. It needs the team's sign-off and an answer to ADR-0007 O1 before it can be accepted.

**Questions for @example-architect**

1. What should a non-M2M token without a `tenant-id` claim get? The notes don't cover this case. I assumed HTTP 403 with `CALLER_TENANT_MISMATCH` (ADR-0007 O1).
2. Does the safety of service account tokens depend on the audience `netcracker`? The notes give example/platform ADR-0012 R3 as a reason, but that rule only covers the tokens that platform services request. It does not make token-gate refuse a token with another audience, so I left it out of the justification. If the audience matters for safety, token-gate needs a rule that checks it. Does one of its records already have such a rule?
3. Where does a request name its tenant: a header, the path, or something else? ADR-0007 R3 should say so if no existing record does.

**What I left out of the rules**

- **`TOKEN_ISSUER_UNKNOWN` in the mode `legacy`:** this already follows from ADR-0004 R1 and ADR-0003 R4, so a new rule would only repeat them.
- **"A token that is not M2M never reaches another tenant":** ADR-0007 R3 already requires this.

**Please check before merging**

- I had no checkout, so the title and file name of ADR-0004 are placeholders (`TITLE-TBD`, `0004-TBD.md`).
- I tagged all three rules `verify`. If the tenant check will live in `internal/server`, change the tag of ADR-0007 R3 to `server`.
- I saw only the existing rules you quoted, so search the other records for rules on tenants or M2M tokens that might conflict.
- The notes record no rejected alternatives. ADR-0007 A1 and ADR-0007 A2 are my own, as are the reasons given for ADR-0007 R1 and ADR-0007 R3, so please confirm or correct them.
- I left out the owner and approver fields. If your existing records have them, add them. Who should be listed there?

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject a request whose token fails verification before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: TITLE-TBD](0005-TBD.md)

## Context

Token-gate checks the token of each request before policy evaluation. Verification consists of several checks, and each
failure has a code. Most failures mean that the token itself is unacceptable, so sending the same request again does
not help. A failure for lack of provider keys is different: the token may be valid, and the same request may succeed
once the keys arrive.

## Decision

We will reject a request whose token in `Authorization` fails verification before policy evaluation, with HTTP 401 and
the code of the failed check, except where missing provider keys call for a retry.

### Rules

- **R1** (`verify`). A request whose token in `Authorization` fails verification does not reach policy evaluation and
  gets HTTP 401 with the code of the check that failed. As long as ADR-0005 R2 binds, a request whose token gets
  `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead of HTTP 401.

### Justification

Rejecting the request before policy evaluation keeps policies from acting on claims that nobody has verified. The code
of the failed check shows the caller what to correct (R1).

A token that gets `TOKEN_KEYS_UNAVAILABLE` has not been shown to be invalid. HTTP 401 would tell the client to replace
the token, while the response of ADR-0005 R2 lets it retry with the same one (R1).

### Alternatives considered

- **A1. Return HTTP 401 for `TOKEN_KEYS_UNAVAILABLE` too.** Rejected by R1: the client would treat a possibly valid
  token as refused instead of retrying.
- **A2. Pass a request whose token fails verification to policy evaluation as an anonymous request.** Rejected by R1:
  every policy would have to handle failed verification, and the caller would lose the code of the failed check.

## Consequences

Negative:

- A policy cannot allow a request that carries an invalid token, even for a resource that is open to everyone (R1). In
  return, no policy has to handle a token that failed verification.
- The code reveals to any caller which check refused the token (R1). In return, a legitimate caller can diagnose the
  failure without access to the service's logs.
````

### Message to the user

I drafted ADR-0007 with the status `Proposed`. It has one rule and no open points, so it can be accepted once the team signs off.

The exception for `TOKEN_KEYS_UNAVAILABLE` is part of ADR-0007 R1. It points to ADR-0005 R2 and does not repeat the response, so ADR-0005 stays the only place that defines it. No accepted record needs a change for the rules you quoted.

**Questions for @example-architect**

1. Which code does a service account token get when its namespace is not in the topology file? ADR-0007 R1 requires the code of the failed check, but ADR-0004 R5 as quoted names none. If no record or published interface defines that code, it needs a decision.
2. What should a request with no token in `Authorization` get? The notes cover only a token that fails verification, so ADR-0007 R1 does not decide this case. Does an existing record cover it?

**Please check before merging**

- I had no checkout, so the title and file name of ADR-0005 are placeholders (`TITLE-TBD`, `0005-TBD.md`).
- I tagged ADR-0007 R1 `verify`, like the existing rules that return HTTP 401. If `internal/server` writes these responses, change the tag to `server`.
- I saw only the existing rules you quoted, so search the other records for a verification failure that gets a response other than HTTP 401. It would conflict with ADR-0007 R1.
- The notes give only one reason: the client should retry when keys are unavailable. The other reasons, ADR-0007 A1, ADR-0007 A2, and the listed costs are my own, so please confirm or correct them.
- I left out the owner and approver fields. If your existing records have them, add them. Who should be listed there?
