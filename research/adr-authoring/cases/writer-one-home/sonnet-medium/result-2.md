## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-name-another-tenant.md

````markdown
# Let an M2M token name any tenant, and limit every other token to its own tenant

## Status

Proposed

### Related ADRs

- ADR-0003
- ADR-0004
- example/platform ADR-0012

## Context

The gate checks the token in `Authorization` of each request before policy evaluation. That token is a realm token or a
service account token. Some callers are machines that act across tenants, and others may act only within one tenant.

`M2M_AUTH_MODE` determines whether the providers file has a provider of service account tokens (ADR-0004 R1). In the
mode `legacy` it has none, so a service account token fails the issuer check of ADR-0003 R4 and never reaches the tenant
check.

## Decision

We will let an M2M token name any tenant, and let every other token reach only the tenant of its own `tenant-id` claim.
Every service account token is an M2M token, and a realm token is one when it holds the role `ROLE_M2M`.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token.
- **named tenant**: the tenant that a request names in `<where a request names its tenant>`.

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token when its `realm_access.roles` holds `ROLE_M2M`,
  and only then.
- **R2** (`verify`). Every service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). For a request whose token in `Authorization` passes verification, an M2M token may name any tenant.
  A request with any other token gets HTTP 403 with `CALLER_TENANT_MISMATCH` when its named tenant differs from the
  value of the token's `tenant-id` claim. A token with no `tenant-id` claim has no tenant of its own, so every named
  tenant differs.

### Justification

The architect judged R2 safe because the gate already limits which service account tokens it accepts, by their subject
(ADR-0004 R3) and by their namespace (ADR-0004 R5).

The meeting also cited the audience rule example/platform ADR-0012 R3. That rule covers the tokens that services of the
platform request. It does not limit which service account tokens can reach the gate, so the safety of R2 does not rest
on it here.

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- Any service account in a listed namespace may name any tenant (R2). The subject check of ADR-0004 R3 and the namespace
  check of ADR-0004 R5 do not narrow this to particular service accounts.

## Open points

- **O1.** Where does a request name its tenant, such as a header, a path segment, or a field of the body?
  @example-architect decides. The answer affects R3.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Please check these points before approval.

1. **The audience argument is weaker than the notes state.** The notes say that example/platform ADR-0012 R3 gives every service account token the audience `netcracker`. The rule covers only tokens that a service of the platform requests. A pod in a listed namespace that is not such a service could hold a token with another audience. None of the rules cited in the notes makes the gate check `aud`. If the gate does not check it elsewhere, ADR-0007 R2 makes such a token an M2M token that may name any tenant. **Should the gate require the audience `netcracker`?** If so, that needs a rule, either in ADR-0007 or in the record that covers service account token verification.
2. **Where does a request name its tenant?** This is ADR-0007 O1, and it blocks acceptance.
3. **Does this change what an existing installation allows on upgrade?** If it does, the record needs a rule that states what that installation gets.

Choices I made that you may want to change:

- The `legacy` mode behavior has no rule of its own, because ADR-0003 R4 and ADR-0004 R1 already produce it. It is described in Context.
- A token that is not M2M and has no `tenant-id` claim gets `CALLER_TENANT_MISMATCH` for any tenant. I derived this from "never reaches another tenant".
- I tagged the rules `verify`. If `server` will run the tenant check, change the tag of ADR-0007 R3.

The entries under **Related ADRs** have no titles or links because I don't have them. Add them before merging.

## Request 2

### File: docs/adr/0007-reject-a-token-that-fails-verification-before-policy-evaluation.md

````markdown
# Reject a token that fails verification with HTTP 401 before policy evaluation, unless its keys are unavailable

## Status

Proposed

### Related ADRs

- ADR-0005

## Context

The gate checks the token in `Authorization` of each request before policy evaluation. A check can fail because of the
token itself. It can also fail with `TOKEN_KEYS_UNAVAILABLE`, when the gate has had no keys for the token's provider
since it started.

## Decision

We will reject a request whose token in `Authorization` fails verification with HTTP 401 before policy evaluation. A
token that gets `TOKEN_KEYS_UNAVAILABLE` gets a response that makes the client retry.

### Terms

- **fails verification**: a check that the gate runs on the token before policy evaluation refuses the token.

### Rules

#### Rejected tokens

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401, with the code
  of the check that failed, and does not reach policy evaluation. The exception is a token that gets
  `TOKEN_KEYS_UNAVAILABLE`: its request gets the response of ADR-0005 R2 instead of HTTP 401.

### Justification

A token that gets `TOKEN_KEYS_UNAVAILABLE` could not be checked for lack of keys, and the client should retry such a
request (R1).

### Alternatives considered

- **A1. Return HTTP 401 for every token that fails verification, including one that gets `TOKEN_KEYS_UNAVAILABLE`.**
  Rejected by R1: the client is meant to retry when keys are unavailable.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. It has no open points, so it can move to `Accepted`, with a date, once the team signs off.

- **Existing records:** ADR-0003 R4 and ADR-0004 R3 already require HTTP 401 for their own checks. They agree with ADR-0007 R1, so nothing is replaced. The `TOKEN_KEYS_UNAVAILABLE` case is left to ADR-0005 R2.
- **Please confirm the code for the namespace check:** ADR-0007 R1 requires the code of the failed check, but ADR-0004 R5, as given to me, names none. Which code does a token from an unlisted namespace get? If it has none yet, one has to be decided.
- **Layers:** I tagged ADR-0007 R1 `verify` and `server`, without seeing the code.
- **Link:** the ADR-0005 entry under **Related ADRs** has no title or link because I don't have them. Add them before merging.
