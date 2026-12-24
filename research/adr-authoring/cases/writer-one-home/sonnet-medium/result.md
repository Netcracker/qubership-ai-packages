## Request 1

### File: docs/adr/0007-let-only-m2m-tokens-name-another-tenant.md

````markdown
# Let only M2M tokens reach a tenant other than their own

## Status

Proposed

### Related ADRs

- ADR-0004
- example/platform ADR-0012

## Context

token-gate receives two kinds of token in `Authorization`: realm tokens and service account tokens. It has to decide
which of them belong to machine-to-machine (M2M) callers, because those callers act across tenants.

## Decision

We will treat service account tokens, and realm tokens with the role `ROLE_M2M`, as M2M tokens, and let only M2M tokens
reach a tenant other than their own.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token.

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token when its `realm_access.roles` holds `ROLE_M2M`,
  and only then.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose token in `Authorization` is not an M2M token, and that names a tenant other than the
  one in the token's `tenant-id` claim, gets HTTP 403 with `CALLER_TENANT_MISMATCH`. A token without a `tenant-id`
  claim therefore reaches no tenant. A request with an M2M token may name any tenant.

### Justification

Treating every accepted service account token as an M2M token (R2) relies on the limits on which of those tokens
token-gate accepts: the check of the subject (ADR-0004 R3) and the check of the namespace against the topology file
(ADR-0004 R5).

## Consequences

Negative:

- Every service account in a namespace that the topology file lists can reach every tenant (R2, R3).

## Open points

- **O1.** Does R2 cover a service account token whose audience is not `netcracker`? The meeting gave that audience as a
  reason why R2 is safe. However, example/platform ADR-0012 R3, on the audience of the tokens that services of the
  platform request, does not cover a token that another workload requests. The answers under consideration are: R2
  covers every accepted service account token, whatever its audience; or token-gate treats only a token with the
  audience `netcracker` as an M2M token. @example-architect decides. Affects R2.
````

### Message to the user

I wrote the record as `Proposed`. One open point blocks acceptance.

**Question for @example-architect (O1):** is every accepted service account token an M2M token, whatever its audience, or only one with the audience `netcracker`?

The notes say that example/platform ADR-0012 R3 gives every service account token that audience. The rule covers only tokens that services of the platform request. Nothing you gave me shows that token-gate checks `aud`. If it doesn't, any other workload in a listed namespace gets a token that can reach every tenant. So I did not use the audience as a reason in the record.

Other choices I made:

- **`legacy` mode:** I added no rule for `TOKEN_ISSUER_UNKNOWN`. That result already follows from ADR-0003 R4 and ADR-0004 R1, so a new rule would only repeat them.
- **Missing `tenant-id`:** I read "only the tenant of its own `tenant-id` claim" to mean that a token without the claim, and without M2M status, reaches no tenant (R3). Please confirm that this was intended.
- **Layer:** I tagged all three rules `verify` without seeing the code. Check that the tenant check belongs there.
- **Links and other rules:** add the links under **Related ADRs**, since I don't have the file names. I also saw only some of the existing rules, so check the others for a conflicting rule on tenant access.

## Request 2

### File: docs/adr/0007-reject-a-token-that-fails-verification-with-401.md

````markdown
# Reject a token that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Related ADRs

- ADR-0005

## Context

token-gate checks the token of each request before policy evaluation. A check can refuse the token, or end in
`TOKEN_KEYS_UNAVAILABLE`, for which ADR-0005 R2 sets the response.

## Decision

We will answer a token in `Authorization` that fails verification with HTTP 401 and the code of the failed check, before
policy evaluation, except where the code is `TOKEN_KEYS_UNAVAILABLE`.

### Terms

- **verification**: every check that token-gate runs on a token in `Authorization` to decide whether to accept it.

### Rules

#### Failed verification

- **R1** (`verify`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of the
  check that failed, and does not reach policy evaluation. While ADR-0005 R2 binds the change, a token that gets
  `TOKEN_KEYS_UNAVAILABLE` is an exception to R1, and ADR-0005 R2 decides the response.

### Justification

`TOKEN_KEYS_UNAVAILABLE` is an exception so that the client retries the request (R1).
````

### Message to the user

I wrote the record as `Proposed` and it has no open points. If the architect's decision counts as the team's sign-off, I can set it to `Accepted` and add the date.

- **Exception:** R1 leaves the response for `TOKEN_KEYS_UNAVAILABLE` to ADR-0005 R2 and does not repeat it.
- **Layer:** I tagged R1 `verify` without seeing the code. Check that this is where the response is produced.
- **Links and other rules:** add the link under **Related ADRs**, since I don't have the file name. I also saw only some of the existing rules, so check the others for one that gives a failed token a response other than HTTP 401.
