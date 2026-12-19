## Request 1

### File: docs/adr/0007-m2m-tokens-name-any-tenant.md

````markdown
# Let an M2M token name any tenant and keep every other token in its own tenant

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 to R4.

### Related ADRs

- [ADR-0004: <title>](0004-<slug>.md)
- [example/platform ADR-0012: <title>](<link to the record in example/platform>)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. The token is a realm token or
a service account token, and the request names the tenant it acts on. The service needs to know which of these tokens
may name any tenant, and which may name only its own.

## Decision

We will treat a realm token that holds the role `ROLE_M2M`, and every service account token, as an M2M token. An M2M
token may name any tenant, and a token that is not an M2M token may name only the tenant of its own `tenant-id` claim.

### Terms

- **realm token**: a token that Keycloak signs for a realm.
- **service account token**: a token that the Kubernetes API server signs for a service account.
- **M2M token**: a token in `Authorization` that R1 or R2 makes an M2M token.
- **requested tenant**: the tenant that a request names in `<where a request names its tenant>` (O1).

### Rules

#### Which tokens are M2M tokens

- **R1** (`verify`). A realm token in `Authorization` is an M2M token if and only if its `realm_access.roles` claim
  holds `ROLE_M2M`.
- **R2** (`verify`). A service account token in `Authorization` is an M2M token.

#### Which tenants a token may name

- **R3** (`verify`). A request whose token in `Authorization` is an M2M token may name any tenant. The request does not
  get HTTP 403 with `CALLER_TENANT_MISMATCH`.
- **R4** (`verify`). A request whose token in `Authorization` is not an M2M token gets HTTP 403 with
  `CALLER_TENANT_MISMATCH` when the token has no `tenant-id` claim (O2) or when the claim differs from the requested
  tenant.

### Justification

A service account token needs no role (R2). The service already limits which service account tokens it accepts: the
check of the `sub` claim in ADR-0004 R3 and the check of the namespace in ADR-0004 R5. The audience of the service
account tokens that platform services request comes from example/platform ADR-0012 R3, and O3 asks whether
token-gate must check it. A realm token marks itself as an M2M token with a role in `realm_access.roles` (R1).

Only an M2M token may act across tenants (R3), because every other token stays inside the tenant of its `tenant-id`
claim (R4).

### Alternatives considered

- **A1. Let a token that is not an M2M token reach another tenant when it names one.** Rejected by R4: such a token
  would act on a tenant that its `tenant-id` claim does not name.

## Consequences

Negative:

- A service account token from a namespace that the topology file lists may name any tenant (R2, R3). The team accepts
  this cost because of the checks named under Justification.

## Open points

- **O1.** Where does a request name its tenant (path, header, or body)? The architect decides. It affects the term
  **requested tenant**, R3, and R4.
- **O2.** The notes do not say what a token that is not an M2M token and has no `tenant-id` claim gets. R4 assumes that
  it gets the same HTTP 403 as a token with another tenant. The architect decides. It affects R4.
- **O3.** No rule of token-gate requires the audience `netcracker` on a service account token. The notes rely on
  example/platform ADR-0012 R3, which governs the tokens that platform services request, not the tokens that token-gate
  accepts. Answers: keep as it is, or add a rule to `verify` that refuses a service account token without that
  audience. The architect decides. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It has three open points, so it cannot be `Accepted` yet.

**Questions**
- O1: where does a request name its tenant? The notes don't say, so R3 and R4 carry a visible placeholder.
- O2: what does a token without a `tenant-id` claim get? R4 assumes the same 403 as a token that names another tenant.
- O3: no rule I know of checks the audience `netcracker`. example/platform ADR-0012 R3 governs the tokens that platform services request, not the tokens that token-gate accepts. Should token-gate refuse a service account token without that audience?
- Who is the owner? I put `example-architect` as owner and approver, and you should correct that if it is wrong.

**Placeholders and assumptions**
- The titles, slugs and links in **Related ADRs** are placeholders, because I can't see those files. Fill them in before you publish.
- I tagged all four rules `verify`. I assumed that is where the token is classified and the tenant is checked. Change the tags if the code puts them elsewhere.

**Left out of the rules**
- The note that a service account token gets `TOKEN_ISSUER_UNKNOWN` in the mode `legacy`. ADR-0004 R1 and ADR-0003 R4 already produce that result, so a rule here would state it a second time.
- The sentence "a token that is not M2M never reaches another tenant". It repeats R4.

**Other**
- I didn't change `docs/adr/README.md`. If it lists the records, add ADR-0007 there.
- ADR-0003 and ADR-0004 stay as they are, because this record replaces and adds nothing in them.

## Request 2

### File: docs/adr/0007-refuse-failed-token-before-policy-evaluation.md

````markdown
# Refuse a token that fails verification with HTTP 401 before policy evaluation, except where its keys are unavailable

## Status

Proposed

### Owner

`example-architect`

### Participants and approvers

- Architect, `example-architect`: approves R1 and R2.

### Related ADRs

- [ADR-0005: <title>](0005-<slug>.md)

## Context

token-gate checks the token in `Authorization` of each request before policy evaluation. Each check of the token
refuses a token that fails it with a code, such as `TOKEN_ISSUER_UNKNOWN` or `TOKEN_SUBJECT_INVALID`. A token whose
provider has had no keys since the start gets `TOKEN_KEYS_UNAVAILABLE`, and a client can retry after that.

## Decision

We will refuse a token in `Authorization` that fails verification with HTTP 401 and the code of the failed check before
policy evaluation. A token that gets `TOKEN_KEYS_UNAVAILABLE` gets the retry response instead, so that the client
retries.

### Terms

- **fails verification**: a token in `Authorization` fails verification when a check of `verify` or `keys` refuses it.
  This includes a token that gets `TOKEN_KEYS_UNAVAILABLE` (O2).
- **code of the failed check**: the error code that the check which refused the token names (O1).

### Rules

#### Refusal of a token

- **R1** (`verify`, `server`). A request whose token in `Authorization` fails verification gets HTTP 401 with the code
  of the failed check. The exception is a request whose token gets `TOKEN_KEYS_UNAVAILABLE`: it gets the response
  that ADR-0005 R2 decides for that code instead.
- **R2** (`server`). No policy evaluation runs for a request whose token in `Authorization` fails verification.

### Justification

HTTP 401 with the code of the failed check tells the client which check refused its token (R1). A token that gets
`TOKEN_KEYS_UNAVAILABLE` is not at fault, so its client gets the retry response and can send the request again (R1).
A request that fails verification never reaches policy evaluation (R2).

### Alternatives considered

- **A1. Return HTTP 401 for a token that gets `TOKEN_KEYS_UNAVAILABLE` too.** Rejected by the exception in R1: the
  client would treat the refusal as final and would not retry.

## Consequences

Negative:

- A request whose token is valid still gets no policy evaluation while the keys of its provider are unavailable
  (R1, R2).

## Open points

- **O1.** The namespace check of ADR-0004 R5 names no code in the rule as it is stated, and R1 needs a code from every
  check. Answers: ADR-0004 or the code already names one, or this record's follow-up adds a new code `<code>`. The
  architect decides. It affects R1.
- **O2.** The notes do not say whether policy evaluation runs for a token that gets `TOKEN_KEYS_UNAVAILABLE`. The term
  **fails verification** and R2 assume that it does not run. The architect decides. It affects R2.
````

### Message to the user

I wrote ADR-0007 as `Proposed`. It has two open points, so it cannot be `Accepted` yet.

**Questions**
- O1: which code does a token get from the namespace check of ADR-0004 R5? As the rule is stated, it names none, but R1 needs a code from every check. Which code does that check use today? If it has none yet, which code do you want?
- O2: does policy evaluation run for a token that gets `TOKEN_KEYS_UNAVAILABLE`? I assumed it does not, as the notes say the token fails verification.
- Who is the owner? I put `example-architect` as owner and approver, and you should correct that if it is wrong.

**Placeholders and assumptions**
- The title, slug and link of ADR-0005 under **Related ADRs** are placeholders, because I can't see that file.
- I tagged R1 `verify` and `server`, and R2 `server`. I assumed the check codes come from `verify` and the HTTP status and the policy order belong to `server`. Change the tags if the code differs.

**Precedence and existing records**
- R1 excepts the case of ADR-0005 R2 inside its own text, so the two rules don't contradict each other.
- ADR-0003 and ADR-0004 stay as they are. This record replaces nothing in them.
- I couldn't see the code, so I don't know whether this changes what any caller gets today. Check that before you accept the record. The answer belongs under **Negative**.

**Other**
- I didn't change `docs/adr/README.md`. If it lists the records, add ADR-0007 there.
