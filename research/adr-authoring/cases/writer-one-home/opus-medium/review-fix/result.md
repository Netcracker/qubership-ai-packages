## Request 1

### File: docs/adr/0007-m2m-tokens-and-tenant-access.md

````markdown
# Let an M2M token name any tenant, and limit every other token to the tenant of its `tenant-id` claim

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R3.

### Related ADRs

- [ADR-0003: <title>](0003-<slug>.md)
- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](https://github.com/example/platform/blob/main/<path to the records>/0012-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Two kinds of token reach it:
realm tokens and service account tokens. Some callers are services that act for many tenants. Other callers act for one
tenant, which their token names in the claim `tenant-id`. token-gate needs to tell the two kinds of caller apart, and to
keep a caller of the second kind inside its own tenant.

Service account tokens come from the platform's services. The rule on audiences in example/platform ADR-0012 R3 covers
every service account token that a service of the platform requests.

## Decision

We will treat a realm token with the role `ROLE_M2M` and every service account token as M2M tokens, let an M2M token
name any tenant, and refuse any other token a tenant other than the one in its claim `tenant-id`.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token. No other token is an M2M token.
- **named tenant**: the tenant that a request names in `<where a request names its tenant>`.

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token only when its claim `realm_access.roles` holds
  `ROLE_M2M`.
- **R2** (`verify`). Every service account token in `Authorization` is an M2M token.

#### Tenant access

- **R3** (`verify`). For a request whose token in `Authorization` is accepted by verification, token-gate checks the
  named tenant as follows:
  1. Where the token is an M2M token, every named tenant passes.
  2. Where the token is not an M2M token, the named tenant passes only when it equals the value of the token's claim
     `tenant-id`. Any other named tenant, and every named tenant of a token with no claim `tenant-id`, gets HTTP 403
     with `CALLER_TENANT_MISMATCH`.

### Justification

A role in the realm marks a realm token as an M2M token, so a Keycloak administrator grants the access to every tenant
per client, and a token without the role stays inside its tenant (R1, R3).

A service account token needs no such role (R2), because three rules already limit where one comes from: the subject
prefix of ADR-0004 R3, the namespaces of the topology file in ADR-0004 R5, and the audience of example/platform
ADR-0012 R3. O3 asks whether the third one protects token-gate.

In the mode `legacy`, R2 makes no token an M2M token in practice. The rule on service account providers in ADR-0004 R1
and the rule on unknown issuers in ADR-0003 R4 refuse a service account token in that mode before tenant access is
checked.

A token that is not an M2M token reaches only the tenant of its own claim `tenant-id`, so a user of one tenant cannot
act in another, whatever tenant the request names (R3).

### Alternatives considered

- The meeting notes record no rejected alternative.

## Consequences

Negative:

- An M2M token can act in every tenant (R3). A leaked realm token with `ROLE_M2M`, or in the mode `k8s` any workload
  that runs under a service account in a namespace of the topology file, reaches every tenant, and policy evaluation is
  the only check left. In return, a service that works for many tenants needs one token and not one per tenant.
- A caller whose token is not an M2M token, and that names a tenant other than the one in its claim `tenant-id`, gets
  HTTP 403 with `CALLER_TENANT_MISMATCH` (R3).

## Open points

- **O1.** Where does a request name its tenant: a header, a segment of the path, or another field? The architect,
  `example-architect`, decides. Until then, the term **named tenant** carries a placeholder. Affects R3.
- **O2.** R3 assumes that a token that is not an M2M token and has no claim `tenant-id` gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` for every named tenant. The other answer is that verification refuses such a token with
  HTTP 401 and a code of its own. The architect, `example-architect`, decides. Affects R3.
- **O3.** example/platform ADR-0012 R3 sets the audience `netcracker` only on the tokens that a service of the platform
  requests. No rule that this record cites makes token-gate refuse a service account token whose `aud` lacks
  `netcracker`. Without such a check, a service account token requested with another audience, from a namespace of the
  topology file, is still an M2M token. The answers are: add a rule that refuses such a token, with its code, in this
  record or in one of its own; or rest R2 on ADR-0004 R3 and R5 alone, and drop the audience from the Justification.
  The architect, `example-architect`, decides. Affects R2.
````

### Message to the user

I wrote ADR-0007 in `docs/adr/0007-m2m-tokens-and-tenant-access.md` with the status `Proposed`. It can't be accepted until open points O1 to O3 are settled.

I made some choices you should check:

- **Legacy mode:** the notes say that in the mode `legacy` a service account token gets `TOKEN_ISSUER_UNKNOWN`. I didn't make that a rule. It already follows from the providers-file rule in ADR-0004 R1 and the unknown-issuer rule in ADR-0003 R4, so a second rule would only repeat them. The Justification explains it and cites both rules.
- **"Never reaches another tenant":** the notes say this about a token that isn't M2M. It's the same requirement as the 403 branch, so it's part of R3 and doesn't have its own rule.
- **Layer tags:** no code exists for this yet, so I tagged every rule `verify`. Tell me if the tenant check belongs in `server` instead.
- **Placeholder links:** I don't know the file names of ADR-0003, ADR-0004, or example/platform ADR-0012, or where example/platform keeps its records. The links under **Related ADRs** have placeholders to fill in.

Questions:

1. Where does a request name its tenant (O1)?
2. What should happen to a token that isn't M2M and has no claim `tenant-id`? R3 assumes HTTP 403 with `CALLER_TENANT_MISMATCH` (O2).
3. Does token-gate check the audience `netcracker` anywhere? If not, should it refuse a service account token without that audience (O3)? Without a check, the platform's audience rule doesn't protect token-gate.
4. Do ADR-0003 or ADR-0004 already define "realm token" and "service account token"? If so, I'll replace my definitions with pointers to those records.
5. Did the meeting reject any alternatives, such as requiring a role on service account tokens too? The record says none were recorded.

## Request 2

### File: docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md

````markdown
# Reject a request whose token in `Authorization` fails verification with HTTP 401 before policy evaluation

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1.

### Related ADRs

- [ADR-0004: <title>](0004-<slug>.md)
- [ADR-0005: <title>](0005-<slug>.md)

## Context

token-gate verifies the token in `Authorization` of each request before policy evaluation. Verification runs several
checks, and each failed check reports a code, such as `TOKEN_ISSUER_UNKNOWN`, `TOKEN_SUBJECT_INVALID`, or
`TOKEN_KEYS_UNAVAILABLE`. Most failures stay the same when the client sends the same token again. `TOKEN_KEYS_UNAVAILABLE`
is different: it reports that token-gate has no keys for the token's provider yet, so the same token can pass later.

## Decision

We will answer every request whose token in `Authorization` fails verification with HTTP 401 and the code of the failed
check, before policy evaluation, except where the token gets `TOKEN_KEYS_UNAVAILABLE`.

### Terms

- **verification**: every check that a rule of an `Accepted` record of this repository applies to a token in
  `Authorization` before policy evaluation.

### Rules

#### Failed verification

- **R1** (`server`, `verify`). A request whose token in `Authorization` fails a check of verification gets HTTP 401
  with the code of that check, and policy evaluation does not run for the request. A token that gets
  `TOKEN_KEYS_UNAVAILABLE` is excepted: its request gets the response for `TOKEN_KEYS_UNAVAILABLE` that ADR-0005 R2
  sets.

### Justification

The notes give one reason, and it is for the exception: a client that gets HTTP 401 treats its token as bad, while the
response of ADR-0005 R2 makes it retry, and a token that got `TOKEN_KEYS_UNAVAILABLE` can pass once the keys arrive
(R1).

Because policy evaluation does not run for a token that fails verification, it reads claims only from tokens that
verification accepted. The code in the response lets the client and the operator find which check failed (R1).

### Alternatives considered

- The meeting notes record no rejected alternative.

## Consequences

Negative:

- Each check that verification runs needs a code, so a later record that adds a check also has to name its code, or no
  request can meet R1 for that check. O1 asks for the code of one check that has none.

## Open points

- **O1.** The namespace check of ADR-0004 R5 names no code, so a request that fails only that check can't get "the
  code of that check" under R1. The answers are: a rule in this record that names the code, `<code of the namespace
  check>`; or a record of its own that decides it. The architect, `example-architect`, decides. Affects R1.
- **O2.** R1 assumes that, where a token fails several checks, the code of any one of them meets R1. The other answer is
  the code of the first check in a fixed order, which would take a rule that states the order. The architect,
  `example-architect`, decides. Affects R1.
````

### Message to the user

I wrote ADR-0007 in `docs/adr/0007-reject-unverified-tokens-before-policy-evaluation.md` with the status `Proposed`. It can't be accepted until open points O1 and O2 are settled.

I made some choices you should check:

- **The exception:** R1 points at the keys-outage response of ADR-0005 R2 and doesn't repeat it. ADR-0005 R2 already decides that case, so no existing record needs a replacement.
- **Overlap with ADR-0003 R4 and ADR-0004 R3:** both already give HTTP 401 with their own codes. R1 gives those cases the same answer, so none of the three rules has to give way. R1 also covers every other check and adds that policy evaluation doesn't run.
- **Layer tags:** R1 is tagged `server` and `verify`. The code is in `verify` and the status and pipeline order are in `server`, and both arrive in one change.
- **Placeholder links:** the links to ADR-0004 and ADR-0005 under **Related ADRs** have placeholders because I don't know their file names.

Questions:

1. ADR-0004 R5 rejects a token from a namespace that the topology file doesn't list, but it names no code. Which code should that check report, and should this record or a separate one decide it (O1)?
2. When a token fails more than one check, does the code have to come from a particular check (O2)?
3. A request with no token in `Authorization` doesn't fail any check, so R1 doesn't cover it. Is that answer decided anywhere, or should this record decide it?
4. Did the meeting reject any alternatives? The record says none were recorded.
