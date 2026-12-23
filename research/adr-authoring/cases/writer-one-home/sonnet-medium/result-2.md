## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Treat realm tokens with `ROLE_M2M` and all service account tokens as M2M tokens, and let only M2M tokens name any tenant

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-<file name>.md)
- [ADR-0004](0004-<file name>.md)
- example/platform ADR-0012

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Two kinds of token reach it. A
realm token is signed by Keycloak for a realm. A service account token is signed by the Kubernetes API server for a
service account. The setting `M2M_AUTH_MODE` takes `legacy` or `k8s`.

Some callers are services that act for many tenants, and the rest act for one. The service needs one answer to which
tokens belong to the first group and what that group may reach.

Service account tokens come only from a provider that the providers file holds, and the rule of ADR-0004 on that file
allows such a provider in the mode `k8s` alone. In the mode `legacy`, a service account token therefore gets the
response that ADR-0003 gives a token of an unknown issuer, before any rule of this record applies to it.

## Decision

We will treat a realm token that holds the role `ROLE_M2M`, and every service account token, as an M2M token. Only an
M2M token may name any tenant.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **passes verification**: a token in `Authorization` passes verification when no check of the `verify` layer or the
  `keys` layer refuses it.
- **M2M token**: a token that R1 or R2 makes an M2M token.
- **named tenant**: the tenant that a request names in `<where the request names its tenant>` (O2).

### Rules

#### M2M tokens

- **R1** (`verify`). A realm token in `Authorization` that passes verification is an M2M token where its
  `realm_access.roles` holds `ROLE_M2M`, and is not an M2M token otherwise.
- **R2** (`verify`). A service account token in `Authorization` that passes verification is an M2M token.

#### Tenant access

- **R3** (`verify`). A request whose token in `Authorization` is an M2M token gets no `CALLER_TENANT_MISMATCH`, whatever
  its named tenant is. A request whose token in `Authorization` is not an M2M token gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` where its named tenant differs from the `tenant-id` claim of that token, or where that token
  has no `tenant-id` claim (O3).

### Justification

A service that acts for many tenants needs a token that may name any of them, and a role on the realm token marks such a
service (R1). A service account token can carry the same trust, because three checks bound who holds one. The subject of
a service account token must have the form of a service account (ADR-0004, rule on the subject). The token is accepted
only from a namespace that the topology file lists (ADR-0004, rule on namespaces). The platform gives each service
account token that a platform service requests the audience `netcracker` (example/platform ADR-0012 R3). Together these
make the service account token a safe M2M token (R2). Limiting every other token to the tenant of its own claim keeps
a caller that acts for one tenant out of the others (R3).

## Consequences

Positive:

- A service that acts for many tenants needs no role in the mode `k8s`: its service account token is enough (R2).

Negative:

- Every service account that a listed namespace holds can name any tenant (R2, R3). The record accepts this because of
  the three checks in the Justification.
- The audience `netcracker` is a platform guarantee, and no rule of this record checks it (O1).
- A caller whose token is not an M2M token and that names another tenant gets HTTP 403 with `CALLER_TENANT_MISMATCH`
  (R3).
- R2 reaches a token only in the mode `k8s`, because in the mode `legacy` the token is refused first (Context).

## Open points

- **O1.** Does token-gate itself require the audience `netcracker` on a service account token? The answers are: (a) no,
  it relies on example/platform ADR-0012 R3, which binds what platform services request and not what token-gate accepts,
  so a token with another audience from a listed namespace is an M2M token; (b) yes, and a rule of the `verify` layer
  refuses such a token. @example-architect decides. It affects R2.
- **O2.** Where does a request name its tenant (a path segment, a header, or a body field)? @example-architect decides.
  It affects R3 and the term named tenant.
- **O3.** The record assumes that a token that is not an M2M token and has no `tenant-id` claim gets
  `CALLER_TENANT_MISMATCH` for every named tenant. The other answer is a different response for the missing claim.
  @example-architect decides. It affects R3.
````

### Message to the user

I wrote the record as `Proposed`, number 0007. These points need your input:

- **Open points.** O1, O2, and O3 block acceptance.
  - **O1, audience.** The notes call a service account token safe partly because example/platform ADR-0012 R3 gives it the audience `netcracker`. That rule binds what platform services request. No rule of token-gate checks the audience, so a token from a listed namespace with another audience would also be an M2M token. Should token-gate require the audience?
  - **O2, tenant source.** The notes do not say where a request names its tenant, so R3 and the term **named tenant** carry a placeholder.
  - **O3, missing claim.** The notes do not say what a non-M2M token with no `tenant-id` claim gets. I assumed `CALLER_TENANT_MISMATCH`.
- **Left out of the rules.**
  - **Legacy mode.** "In `legacy` a service account token gets `TOKEN_ISSUER_UNKNOWN`" is already decided by ADR-0003 R4 and ADR-0004 R1. A second rule would restate them. The record mentions it only as a consequence.
  - **No cross-tenant access.** "A token that is not M2M never reaches another tenant" repeats the second half of R3.
- **Upgrade behavior.** I don't know what a non-M2M token that names another tenant gets today. If that is not already 403, say so, because a rule must then state what an existing installation gets on upgrade.
- **Layer tags.** I tagged all three rules `verify`, since they decide on token claims. If the tenant check lives in `server`, change the tag on R3.
- **Links.** I don't know the file names of ADR-0003 and ADR-0004, so their links hold placeholders. The example/platform ADR-0012 entry has no link, because I don't know the path. Fill these in.
- **Metadata.** I left out Owner and Participants, because I don't know whether the existing records carry those fields.
- **Existing records.** No existing record needs an edit.

## Request 2

### File: docs/adr/0007-response-to-a-token-that-fails-verification.md

````markdown
# Answer a token that fails verification with HTTP 401 and the code of the failed check, before policy evaluation

## Status

Proposed

### Related ADRs

- [ADR-0003](0003-<file name>.md)
- [ADR-0004](0004-<file name>.md)
- [ADR-0005](0005-<file name>.md): R1 makes the response of ADR-0005 R2 the exception to its own response.

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Existing records already give
two checks a response of their own: a token of an unknown issuer (ADR-0003) and a token with an invalid subject
(ADR-0004) each get HTTP 401 with a code. A token whose keys are unavailable gets HTTP 503 with a retry delay
(ADR-0005). ADR-0004 also accepts a service account token only from a listed namespace, and names no response for a
token from any other namespace. No record states the response to a failed check in general, or says that policy
evaluation does not run after one.

## Decision

We will answer a token in `Authorization` that fails verification with HTTP 401 and the code of the check that failed,
and we will not run policy evaluation for it. A token whose keys are unavailable is the exception, so that its client
retries.

### Terms

- **fails verification**: a token in `Authorization` fails verification when a check of the `verify` layer or the `keys`
  layer refuses it with a code.
- **code**: the error code in the response, such as the code of the unknown issuer check in ADR-0003.

### Rules

#### Response

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code
  of the check that failed. Where the token gets `TOKEN_KEYS_UNAVAILABLE`, the request gets the response of ADR-0005 R2
  instead.

#### Order

- **R2** (`server`). Policy evaluation does not run for a request whose token in `Authorization` fails verification,
  whatever the code of the failed check is (O2).

### Justification

A token that fails a check will fail it again, so the client gets a 401 with the code that names the check, and it has
nothing to retry (R1). A token whose keys are unavailable may pass once the keys load, so the client gets the response
that tells it to retry (R1). Policy evaluation decides on a caller that verification has already accepted, so it has
nothing to decide for a token that failed (R2).

## Consequences

Negative:

- A service account token from a namespace that the topology file does not list gets HTTP 401 under R1, with a code that
  no record names yet (O1).

## Open points

- **O1.** ADR-0004 refuses a service account token from an unlisted namespace but names no code for it, so R1 gives no
  code for that check. Which code does that check use? @example-architect decides. It affects R1. Any other check of the
  `verify` or `keys` layer that has no code needs the same answer.
- **O2.** The record assumes that R2 also covers a token that gets `TOKEN_KEYS_UNAVAILABLE`, so that no request with an
  unverified token reaches policy evaluation. The other answer is that the retry response is sent after policy
  evaluation. @example-architect decides. It affects R2.
````

### Message to the user

I wrote the record as `Proposed`, number 0007. These points need your input:

- **Open points.** O1 and O2 block acceptance.
  - **O1, missing code.** ADR-0004 R5 refuses a token from an unlisted namespace but names no code. R1 says "the code of the check that failed", so that case has no code to return. Which code should it get? Any other check with no code needs the same answer.
  - **O2, retry response.** The notes say the retry response replaces the 401. They do not say whether policy evaluation still runs for it. I assumed it does not.
- **Overlap with existing rules.** For an unknown issuer (ADR-0003 R4) and an invalid subject (ADR-0004 R3), R1 gives the same result as those rules. The new part is the general case and the order in R2. The two rules stay as they are and are not replaced.
- **Conflict avoided.** The exception in R1 points at ADR-0005 R2 by number, so ADR-0005 R2 and R1 do not contradict each other. ADR-0005 needs no edit.
- **Links.** I don't know the file names of ADR-0003, ADR-0004, and ADR-0005, so their links hold placeholders. Fill them in.
- **Metadata.** I left out Owner and Participants, because I don't know whether the existing records carry those fields.
