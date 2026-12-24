## Request 1

### File: docs/adr/0007-let-m2m-tokens-name-any-tenant.md

````markdown
# Let M2M tokens name any tenant, and hold every other token to its own tenant

## Status

Proposed

### Related ADRs

- [ADR-0004: TBD](0004-TBD.md)
- [example/platform ADR-0012: TBD](TBD)

## Context

token-gate checks the token of each request before policy evaluation. A realm token carries the roles of its caller in
`realm_access.roles`. A service account token has no such claim, so a test of roles cannot classify it.

## Decision

We will let a request with an M2M token name any tenant, and hold a request with any other token to the tenant of that
token's `tenant-id` claim. A realm token counts as M2M by its role, and a service account token counts as M2M by its
kind.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **verified token**: a token in `Authorization` that has passed every check of the `verify` and `keys` layers.
- **M2M token**: a verified token that R1 or R2 classifies as M2M.
- **requested tenant**: the tenant that a request names in `<request field>`.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A verified realm token is an M2M token when its `realm_access.roles` claim holds `ROLE_M2M`, and is
  not an M2M token otherwise.
- **R2** (`verify`). Every verified service account token is an M2M token.

#### Which tenants a token may name

- **R3** (`server`). A request with an M2M token never gets `CALLER_TENANT_MISMATCH`, whichever tenant is its requested
  tenant.
- **R4** (`server`). A request that names a tenant and carries a verified token that is not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH`, unless the requested tenant equals the `tenant-id` claim of that token.

### Justification

Classifying a service account token by its kind alone is safe because a verified one has passed the subject check of
ADR-0004 R3 and the namespace check of ADR-0004 R5 (R2).

## Consequences

Negative:

- Every workload whose token passes the namespace check of ADR-0004 R5 can name every tenant (R2, R3). A change that
  makes that check accept another namespace therefore also grants its workloads access across tenants.

## Open points

- **O1.** Is a service account token an M2M token whatever its audience? The architecture meeting counted the audience of
  example/platform ADR-0012 R3 among the reasons that R2 is safe. That rule covers the tokens that services of the
  platform request, and does not limit which tokens token-gate receives. Either R2 stays as written and relies on the
  subject and namespace checks alone, or R2 covers only a token with that audience and a further rule states what any
  other service account token gets. @example-architect decides. Affects R2.
- **O2.** Which part of the request, such as a header or a path segment, names the requested tenant? The answer replaces
  `<request field>` in **Terms**. @example-architect decides. Affects R3 and R4.
````

### Message to the user

I drafted ADR-0007 as `Proposed`. Two questions for @example-architect block its acceptance:

1. **Does the audience of a service account token matter (ADR-0007 O1)?** The notes say that example/platform ADR-0012 R3 gives every such token the audience `netcracker`. The rule covers only tokens that a service of the platform requests. A token requested by anything else can carry another audience, and none of the rules you gave me makes token-gate check it. I therefore based the safety argument on ADR-0004 R3 and ADR-0004 R5 alone. Should ADR-0007 R2 also require the audience? If an existing record already requires that check, point me to it and I will cite it instead.
2. **Where does a request name its tenant (ADR-0007 O2)?** The notes don't say, so the record has the placeholder `<request field>`.

I left two statements from the notes out of the rules:

- **A service account token in the mode `legacy` gets `TOKEN_ISSUER_UNKNOWN`.** This already follows from ADR-0004 R1 and ADR-0003 R4, and a second copy could drift from them.
- **A token that is not M2M never reaches another tenant.** ADR-0007 R4 already requires this.

Please check these points:

- **Missing `tenant-id`:** under ADR-0007 R4, a token that is not M2M and has no `tenant-id` claim gets HTTP 403 for any tenant it names.
- **Failed verification:** the tenant rules apply only to a token that passed verification, so the existing 401 and 503 responses are unaffected.
- **Layers:** I tagged ADR-0007 R3 and ADR-0007 R4 `server` without seeing the code. Change the tag if the tenant check belongs elsewhere.
- **Links:** replace each `TBD` under **Related ADRs** before merging. I don't have the titles and file names of ADR-0004 and example/platform ADR-0012.

## Request 2

### File: docs/adr/0007-refuse-a-token-that-fails-verification-with-401.md

````markdown
# Refuse a token that fails verification with HTTP 401, unless its keys are unavailable

## Status

Proposed

### Related ADRs

- [ADR-0005: TBD](0005-TBD.md)

## Context

token-gate runs several checks on the token of a request, and each check has its own error code.
`TOKEN_KEYS_UNAVAILABLE` differs from the other codes: it reports that token-gate has no keys to check the token with,
and the token itself may be valid.

## Decision

We will refuse a request whose token in `Authorization` fails verification with HTTP 401 before policy evaluation, and
name the check that failed by its code. A token that gets `TOKEN_KEYS_UNAVAILABLE` is the exception, so that the client
retries.

### Terms

- **fails verification**: a token in `Authorization` fails verification when any check of the `verify` or `keys` layer
  gives it an error code. A request without a token in `Authorization` is outside this term.

### Rules

- **R1** (`verify`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code of the check
  that failed, and policy evaluation does not run for that request. While ADR-0005 R2 binds the change, a request whose
  token gets `TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 instead of HTTP 401.

### Justification

HTTP 401 would report a token as refused although token-gate could not check it. The exception in R1 lets the client
retry with the same token.
````

### Message to the user

I drafted ADR-0007 as `Proposed`, with one rule and no open points. The notes don't say whether the team has signed off. If it has, give me the acceptance date and I will set `Accepted`.

- **Exception:** ADR-0007 R1 points at ADR-0005 R2 for `TOKEN_KEYS_UNAVAILABLE` and does not repeat the status or the header, so the response stays defined in one place.
- **Existing records:** none of the rules you gave me needs replacing. ADR-0003 R4 and ADR-0004 R3 require the same HTTP 401 for their own cases.

Two questions, neither of which blocks the draft:

1. **Which code does a service account token get when its namespace is not in the topology file?** ADR-0004 R5 names none, while ADR-0007 R1 requires the code of the failed check. If the code isn't recorded anywhere, it needs a decision.
2. **What does a request with no token in `Authorization` get?** The notes cover only a token that fails verification, so ADR-0007 R1 leaves this case out. Is it settled in another record?

Before merging, replace each `TBD` in the link to ADR-0005, because I don't have its title and file name. I also chose the layer `verify` without seeing the code, to match ADR-0003 R4 and ADR-0004 R3.
