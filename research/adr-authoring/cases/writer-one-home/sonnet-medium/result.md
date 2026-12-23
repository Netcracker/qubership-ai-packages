## Request 1

### File: docs/adr/0007-let-only-m2m-token-reach-another-tenant.md

````markdown
# Let only an M2M token reach a tenant other than its own

## Status

Proposed

### Related ADRs

- ADR-0003
- ADR-0004
- example/platform ADR-0012

## Context

A token in `Authorization` can be a realm token, which Keycloak signs for a realm, or a service account token, which
the Kubernetes API server signs for a service account. A request names a tenant, and a token can name its own tenant in
the claim `tenant-id`. Which tenants a request may reach depends on whether its token is a machine-to-machine (M2M)
token.

## Decision

We will treat a service account token, and a realm token with the role `ROLE_M2M`, as an M2M token, and let only an M2M
token reach a tenant other than the one in its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token that R1 classifies as M2M.

### Rules

#### M2M tokens

- **R1** (`verify`). A token in `Authorization` is an M2M token if it is a service account token, or if it is a realm
  token whose `realm_access.roles` holds `ROLE_M2M`. No other token in `Authorization` is an M2M token.

#### Tenant access

- **R2** (`verify`). A request with an M2M token in `Authorization` may name any tenant. A request with any other token
  in `Authorization` may name only the tenant in that token's `tenant-id` claim, and gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` if it names another one.

### Justification

A service account token is treated as M2M without a role (R1) because verification already limits which of these tokens
are accepted: by the subject check of ADR-0004 R3 and by the namespace list of ADR-0004 R5.

The meeting also relied on the audience `netcracker` of example/platform ADR-0012 R3. That rule covers the tokens that
services of the platform request, not every service account token (O1).

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- A service account token that `token-gate` accepts can reach every tenant (R1, R2). Whoever obtains such a token gets
  the same access.
- In the mode `legacy`, the providers file has no provider for service account tokens (ADR-0004 R1), so these tokens
  fail the issuer check of ADR-0003 R4. In that mode, a caller needs a realm token with `ROLE_M2M` to reach another
  tenant.

## Open points

- **O1.** Is a service account token without the audience `netcracker` an M2M token? example/platform ADR-0012 R3 does
  not give that audience to a token that something other than a platform service requests. The answers under
  consideration are:
  - yes, as R1 states;
  - no, only a service account token with the audience `netcracker` is an M2M token.

  @example-architect decides. The answer affects R1 and R2.
````

### Message to the user

I wrote the record as `Proposed`, with one open point that blocks acceptance.

**Question for @example-architect (ADR-0007 O1):** the notes say that example/platform ADR-0012 R3 gives *every* service account token the audience `netcracker`. The rule covers only tokens that a service of the platform requests. So it does not support the safety argument for other workloads in a listed namespace. If `token-gate` accepts such a token without that audience, the token can reach every tenant.

- If an existing `token-gate` rule already requires the audience, cite it in the Justification and drop ADR-0007 O1.
- If none does, decide whether any accepted service account token is M2M, or only one with the audience `netcracker`.

Also check these:

- **`legacy` mode:** I recorded this as a consequence, not a new rule, because it follows from ADR-0003 R4 and ADR-0004 R1.
- **Missing `tenant-id`:** I read ADR-0007 R2 to mean that a non-M2M token without this claim can reach no tenant. Confirm that this is intended.
- **Naming a tenant:** the notes don't say how a request names its tenant, such as by a header or a path. Add it to the record if the code doesn't already settle it.
- **Existing callers:** if non-M2M callers can reach other tenants today, they will start getting HTTP 403. The notes don't say how an existing installation should handle the upgrade.
- **Links:** I didn't have the filenames of the related records, so add the links under **Related ADRs**.
- **Conflicts:** I could check only the existing rules quoted to me, not the full records.

Once ADR-0007 O1 is settled and the team signs off, set the status to `Accepted` and add the date.

## Request 2

### File: docs/adr/0007-reject-unverified-token-with-401-before-policy-evaluation.md

````markdown
# Reject a token that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Related ADRs

- ADR-0005

## Context

`token-gate` checks the token of each request before policy evaluation. A failed check has an error code, such as
`TOKEN_ISSUER_UNKNOWN` or `TOKEN_SUBJECT_INVALID`. The code `TOKEN_KEYS_UNAVAILABLE` differs from these: it reports that
the keys needed to verify the token are missing, so a later attempt with the same token can succeed.

## Decision

We will reject a token in `Authorization` that fails verification before policy evaluation, with HTTP 401 and the code
of the failed check, except where the keys to verify it are unavailable.

### Rules

#### Response to a failed verification

- **R1** (`verify`). A token in `Authorization` that fails verification gets HTTP 401 before policy evaluation, with the
  code of the check that failed. While ADR-0005 R2 binds, a token that gets `TOKEN_KEYS_UNAVAILABLE` is an exception,
  and gets the response of ADR-0005 R2 instead.

### Justification

A token that gets `TOKEN_KEYS_UNAVAILABLE` has not been shown to be invalid. It gets the response for unavailable keys
of ADR-0005 R2, so that the client retries (R1).

### Alternatives considered

- **A1. Return HTTP 401 for every failed verification, including `TOKEN_KEYS_UNAVAILABLE`.** The client would not get
  the response that makes it retry. Rejected by R1.

## Consequences

Negative:

- The error code shows a caller, including an unauthenticated one, which check its token failed (R1).
````

### Message to the user

I wrote the record as `Proposed`, with no open points. If the meeting's decision counts as the team's sign-off, I can set it to `Accepted` and add the date.

- **Overlap:** ADR-0003 R4 and ADR-0004 R3 already require HTTP 401 for their own checks. ADR-0007 R1 agrees with them and states the general case, so it replaces neither.
- **Error codes in responses:** I listed their visibility to unauthenticated callers as an accepted cost. The notes don't mention it, so remove it if the team doesn't see it that way.
- **Link:** I didn't have the filename of ADR-0005, so add the link under **Related ADRs**.
- **Conflicts:** I could check only the existing rules quoted to me, not the full records.
