## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-name-any-tenant.md

````markdown
# Let only M2M tokens name a tenant other than their own

## Status

Proposed

### Related ADRs

- ADR-0004
- example/platform ADR-0012

## Context

token-gate checks the token of each request before policy evaluation. Callers send realm tokens, which Keycloak signs
for a realm, and service account tokens, which the Kubernetes API server signs for a service account. A request can
name a tenant, so token-gate has to decide which tokens are limited to one tenant.

## Decision

We will treat service account tokens, and realm tokens that hold the role `ROLE_M2M`, as M2M tokens. Only an M2M token
may name a tenant other than the one in its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 names.

### Rules

#### Tenant access

- **R1** (`verify`). A token in `Authorization` is an M2M token only if it is a service account token, or a realm token
  whose `realm_access.roles` holds `ROLE_M2M`. Every such token is an M2M token.
- **R2** (`verify`). A request whose token in `Authorization` is not an M2M token, and that names a tenant other than
  the one in the token's `tenant-id` claim, gets HTTP 403 with `CALLER_TENANT_MISMATCH`. This includes every named
  tenant when the token has no `tenant-id` claim. A request with an M2M token may name any tenant.

### Justification

Service account tokens count as M2M tokens (R1) because token-gate accepts only some of them: the subject check of
ADR-0004 R3 and the namespace check of ADR-0004 R5 limit which ones pass.

The meeting also relied on the audience `netcracker` of example/platform ADR-0012 R3. That rule covers the tokens that
services of the platform request. It does not show that every service account token that reaches token-gate carries the
audience (O1).

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- Any service account token that token-gate accepts can name any tenant, so every workload that can obtain such a token
  in a listed namespace is trusted with all tenants.
- Whoever can assign `ROLE_M2M` in an accepted realm can give a caller access to all tenants.

## Open points

- **O1.** Must a service account token carry the audience `netcracker` to be an M2M token? @example-architect decides.
  The answers under consideration affect R1:
  - No: every service account token that token-gate accepts is an M2M token, as R1 states.
  - Yes: a service account token without that audience is not an M2M token.
  - Yes, and more strictly: token-gate rejects a service account token without that audience during verification.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. ADR-0007 O1 blocks acceptance.

**Please check the safety argument.** The notes say that example/platform ADR-0012 R3 gives every service account token the audience `netcracker`. The rule covers only tokens that **a service of the platform requests**. A token requested by something else in a listed namespace, such as a third-party workload or a default mounted token, is not covered. The rules cited in the notes don't make token-gate check `aud`. If such a token passes the other checks, it can name any tenant. Should token-gate require the audience (ADR-0007 O1)?

**Left out of the rules:**
- **`legacy` mode:** `TOKEN_ISSUER_UNKNOWN` for a service account token already follows from ADR-0004 R1 and ADR-0003 R4, so a new rule would only repeat them.
- **"Never reaches another tenant":** ADR-0007 R2 covers it.

**To confirm:**
- How does a request name a tenant (header, path, or parameter)? The notes don't say, and ADR-0007 R2 depends on it.
- I read "only the tenant of its own `tenant-id` claim" to mean that a non-M2M token without the claim gets 403 for any named tenant.
- I tagged both rules `verify` without seeing the code.
- If this changes what existing installations accept or reject, the record also needs a rule for what they get on upgrade. Does it?
- If ADR-0007 O1 is settled and the team has signed off, I can mark the record `Accepted`.

I had only the rules quoted to me, so I haven't checked the rest of ADR-0001 to ADR-0006 for conflicts or existing definitions of these terms. Please also add the links under **Related ADRs**, because I don't have the filenames.

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject a token that fails verification before policy evaluation, with 401 unless its keys are unavailable

## Status

Proposed

### Related ADRs

- ADR-0005

## Context

token-gate checks the token of each request before policy evaluation. A check can fail because of the token itself, or
because token-gate has no keys for the token's provider. In the second case, the same token can pass on a later attempt.

## Decision

We will reject a token in `Authorization` that fails verification before policy evaluation, with HTTP 401 and the code
of the failed check. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets a different response, so that the client retries.

### Terms

- **fails verification**: a token in `Authorization` fails verification when a check of the token does not accept it,
  including when the check cannot run for lack of keys.

### Rules

#### Failed verification

- **R1** (`verify`). A request whose token in `Authorization` fails verification is rejected before policy evaluation,
  with HTTP 401 and the code of the check that failed. The exception is a token that gets `TOKEN_KEYS_UNAVAILABLE`:
  its request gets the response of ADR-0005 R2 instead.

### Justification

The client should retry a request whose token gets `TOKEN_KEYS_UNAVAILABLE`, so that token gets the response of
ADR-0005 R2 rather than 401 (R1).

### Alternatives considered

- **A1. Return 401 for a token that gets `TOKEN_KEYS_UNAVAILABLE`, as for any other failed check.** Rejected by R1: the
  client should retry such a request.

## Consequences

Negative:

- A caller, including one that sends a forged token, learns from the code which check failed.
````

### Message to the user

I wrote ADR-0007 as `Proposed`, with a single rule, ADR-0007 R1. It has no open points, so I can mark it `Accepted` once you confirm that the team has signed off.

- **Namespace check:** ADR-0007 R1 returns "the code of the check that failed", but ADR-0004 R5, as quoted to me, names no code or status. Which code does a token from an unlisted namespace get? If none is defined, that needs to be decided.
- **Layer:** I tagged ADR-0007 R1 `verify`, like the other 401 rules, without seeing the code.
- **Existing behavior:** if some failed checks return something other than 401 today, this changes what callers get. The record should then say what existing installations get on upgrade. Is that the case?
- **Coverage:** I had only the rules quoted to me and saw no conflict among them. I haven't checked the rest of ADR-0001 to ADR-0006.
- **Link:** please add the link to ADR-0005 under **Related ADRs**, because I don't have the filename.
