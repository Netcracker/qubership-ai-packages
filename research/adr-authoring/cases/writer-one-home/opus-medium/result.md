## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Let an M2M token name any tenant, and keep every other token to the tenant of its `tenant-id` claim

## Status

Proposed

### Related ADRs

- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](https://github.com/example/platform/blob/<default branch>/<path of ADR-0012>)
- [ADR-0003: <title>](0003-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Two kinds of tokens reach it.
Keycloak signs realm tokens for a realm. The Kubernetes API server signs service account tokens for a service account.
A request names a tenant, and a token may carry a `tenant-id` claim. No record decides which tenants a token in
`Authorization` may reach.

Some callers are services that act for more than one tenant. Users and services that act for one tenant use tokens
that Keycloak signs too, so the issuer alone does not show whether a token belongs to a service that acts for every
tenant.

## Decision

We will treat every service account token, and every realm token with the role `ROLE_M2M`, as an M2M token. An M2M
token may name any tenant. Any other token may reach only the tenant in its `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 makes an M2M token.
- **verified token**: a token in `Authorization` that no check of the layers `verify` and `keys` refuses.
- **named tenant**: the tenant that `<tenant source>` of a request names.

### Rules

#### M2M tokens

- **R1** (`verify`). A token in `Authorization` is an M2M token when it is a service account token, or when it is a
  realm token whose `realm_access.roles` claim holds the string `ROLE_M2M`. No other token in `Authorization` is an M2M
  token.

#### Tenant access

- **R2** (`server`). A request whose token in `Authorization` is a verified token and not an M2M token gets HTTP 403
  with `CALLER_TENANT_MISMATCH` when its named tenant differs from the token's `tenant-id` claim, or when the token has
  no `tenant-id` claim. token-gate refuses no request whose token in `Authorization` is a verified M2M token because of
  the tenant that the request names.

### Justification

A service account token is an M2M token with no role (R1), because other checks already limit which service account
tokens token-gate accepts: the subject check of ADR-0004 R3 and the namespace check of ADR-0004 R5. The notes of the
meeting also cite the audience of example/platform ADR-0012 R3. O2 asks whether that audience protects token-gate while
token-gate does not check the audience itself.

A realm token needs `ROLE_M2M` to be an M2M token (R1), because Keycloak also signs the tokens of callers that act for
one tenant. Those callers stay in the tenant of their `tenant-id` claim (R2).

In the mode `legacy`, no service account token reaches R2. The provider count of ADR-0004 R1 leaves the providers file
with no provider for service account tokens in that mode, and the unknown-issuer check of ADR-0003 R4 sets the result
for such a token.

### Alternatives considered

- **A1. Require `ROLE_M2M` on service account tokens too.** A service account token carries no `realm_access` claim, so
  no service account token would be an M2M token. Rejected by R1.
- **A2. Let any verified token name any tenant, and leave the tenant check to policy evaluation.** A token that is not
  an M2M token could then reach another tenant wherever a policy left out the check. Rejected by R2.

## Consequences

Negative:

- Anyone who can give a user or client the role `ROLE_M2M` in a realm gives its tokens access to every tenant (R1, R2).
  So the role assignments in Keycloak become part of tenant isolation.
- In the mode `k8s`, every service account in a namespace that the topology file lists can send requests for every
  tenant (R1, R2).

## Open points

- **O1.** Which part of a request names the tenant that R2 compares with `tenant-id`: a header, a path segment, or
  another field? @example-architect decides. Affects R2 and the term **named tenant**.
- **O2.** Should `verify` accept a service account token only where its `aud` claim holds `netcracker`? example/platform
  ADR-0012 R3 applies to the tokens that the platform's services request. It does not limit which tokens reach
  token-gate, so without an audience check, a token issued for another audience to a service account in a listed
  namespace is an M2M token. The answers under consideration are a new rule in this record that refuses such a token
  with a named error code, or no audience check and no citation of ADR-0012 R3 in the Justification. @example-architect
  decides. Affects R1.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Two open points keep it from acceptance:

- **O1:** Which part of the request names the tenant that R2 compares with `tenant-id`? Is it a header, a path segment, or something else? Until you answer, R2 has the placeholder `<tenant source>`.
- **O2:** Should token-gate accept a service account token only when its `aud` holds `netcracker`? The notes say example/platform ADR-0012 R3 makes service account tokens safe. That rule only covers the tokens that the platform's services request. Nothing in token-gate checks the audience, so a token issued for another audience to a service account in a listed namespace would still count as an M2M token. Do you want an audience check as a rule, or should the record drop the citation?

Other points:

- **No rule for `legacy` mode.** The note that a service account token gets `TOKEN_ISSUER_UNKNOWN` in the mode `legacy` already follows from ADR-0004 R1 and ADR-0003 R4. A new rule would only repeat them, so the Justification explains it instead.
- **No `tenant-id` claim.** I read "may reach only the tenant of its own `tenant-id` claim" to mean that a token that is not M2M and has no `tenant-id` claim gets `CALLER_TENANT_MISMATCH` for every tenant it names. R2 says so. Tell me if that's not what was meant.
- **Placeholder links.** I don't have the titles or file names of ADR-0003 and ADR-0004, or the path and default branch of example/platform ADR-0012. The links under **Related ADRs** have visible placeholders, so please fill them in before merging.
- **Layer for R2.** I tagged R2 `server`, because the named tenant comes from the request. If the tenant check will live in `internal/verify`, change the tag to `verify`.

## Request 2

### File: docs/adr/0007-refuse-unverified-tokens-before-policy-evaluation.md

````markdown
# Refuse a token that fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0005: <title>](0005-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. The checks live in the layers
`verify` and `keys`, and each one that refuses a token gives it an error code. Some accepted rules about one check also
set the HTTP status of the response. No record sets the response for every check that refuses a token, or decides
whether policy evaluation runs for a request whose token was refused.

A token whose provider has no keys yet can pass on a later attempt, once the keys of its provider arrive.

## Decision

We will refuse a request whose token in `Authorization` fails verification before policy evaluation runs. The response
is HTTP 401 with the code of the check that failed. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the response that
makes the client retry instead.

### Terms

- **fails verification**: a token in `Authorization` fails verification when a check of the layer `verify` or `keys`
  refuses it.

### Rules

#### Requests with a token that fails verification

- **R1** (`server`). Policy evaluation runs for no request whose token in `Authorization` fails verification.
- **R2** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the error
  code of the check that refused the token. While ADR-0005 R2 binds, a request whose token in `Authorization` gets
  `TOKEN_KEYS_UNAVAILABLE` gets the response that ADR-0005 R2 sets for that code instead.

### Justification

Policy evaluation sees only tokens that every check accepted, so no policy has to handle claims that a check refused
(R1). The error code in the response tells the client which check refused its token (R2). A token that gets
`TOKEN_KEYS_UNAVAILABLE` gets the response of ADR-0005 R2 so that the client retries (R2).

### Alternatives considered

- **A1. Pass a refused token to policy evaluation, and let a policy decide the response.** Every policy would then have
  to handle claims that no check accepted. Rejected by R1.
- **A2. Answer `TOKEN_KEYS_UNAVAILABLE` with HTTP 401 like the other codes.** A client treats HTTP 401 as a bad
  credential and does not retry, though the same token can pass once the keys arrive. Rejected by R2.

## Consequences

Negative:

- Any caller learns from the error code which check refused its token, such as whether its issuer is unknown (R2). In
  return, a client can tell what to fix without reading the service's logs.

## Open points

- **O1.** Which error code does a service account token get when the namespace check of ADR-0004 R5 refuses it? That
  rule names no code, so R2 gives such a request HTTP 401 with no defined code. The answers under consideration are a
  new code in a rule of this record, such as `TOKEN_NAMESPACE_UNKNOWN`, or a code in a new record about the namespace
  check. @example-architect decides. Affects R2.
- **O2.** This record assumes that policy evaluation also does not run for a request whose token gets
  `TOKEN_KEYS_UNAVAILABLE` (R1). The notes of the meeting replace only the response for that code. @example-architect
  confirms or limits R1 to the other codes. Affects R1.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. Two open points keep it from acceptance:

- **O1:** Which error code should a service account token get when ADR-0004 R5 refuses it for its namespace? That rule names no code, so the "code of the check that failed" is undefined for it. Should this record add a code such as `TOKEN_NAMESPACE_UNKNOWN`, or should a separate record add it?
- **O2:** I assumed that policy evaluation also doesn't run for a request whose token gets `TOKEN_KEYS_UNAVAILABLE`, and R1 says so. The notes only replace the response for that code. Is that right?

Other points:

- **Overlap with existing rules.** R2 matches ADR-0003 R4 and ADR-0004 R3, which already set HTTP 401 for their own checks, so no accepted rule needs a replacement. ADR-0005 R2 wins for `TOKEN_KEYS_UNAVAILABLE`, and R2 states that exception and the condition under which it holds.
- **Missing token.** The notes don't cover a request that has no `Authorization` header or an empty one. As written, no rule covers it, so the implementer decides. Should it also get HTTP 401 before policy evaluation, and with which code?
- **Placeholder links.** I don't have the titles or file names of ADR-0004 and ADR-0005. The links under **Related ADRs** have visible placeholders, so please fill them in before merging.
