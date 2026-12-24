## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens with `alg` set to `none` before policy evaluation

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a requirement to ADR-0007. ADR-0008 R2 replaces ADR-0007 R4.
  ADR-0008 R3 replaces ADR-0007 R5.

## Context

A caller can put any subject in a token with `alg` set to `none` without signing it. Policy evaluation trusts the
subject it receives. The same token can also have an expired `exp` or lack a `kid`, so more than one reason code
can apply.

## Decision

We will refuse tokens with `alg` set to `none` and give that reason priority over expiration and a missing `kid`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose header has `alg` set to `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401
  and the reason code `TOKEN_EXPIRED`, except when R1 applies. This exception holds only while R1 binds the change.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`, except when R1 applies. This exception holds only while R1 binds the change.

### Justification

A caller can supply a future `exp` and a `kid` without signing the token. R1 prevents the service from passing
that caller's choice of subject to policy evaluation.

## Consequences

Negative:

- Callers that rely on `TOKEN_EXPIRED` or `TOKEN_KID_MISSING` for a token with `alg` set to `none` will receive
  `TOKEN_ALG_NONE` instead (R1, R2, R3). This lets them identify the unsigned token even when another check fails.

Follow-ups:

- On acceptance, add a link to ADR-0008 under **Related ADRs** in ADR-0007. State that ADR-0008 R1 adds a requirement
  to ADR-0007, ADR-0008 R2 replaces ADR-0007 R4, and ADR-0008 R3 replaces ADR-0007 R5.

## Open points

- **O1.** Should `TOKEN_ALG_NONE` take priority when the token has expired, lacks a `kid`, or both? The draft gives
  it priority in all three cases. The alternative is to keep the existing reason codes in those cases. The security
  architect, @security-architect, decides for R1, R2, and R3.
````

### Message to the user

ADR-0007 is accepted and stays as it is. I drafted the new requirement in ADR-0008 R1. The draft assumes `TOKEN_ALG_NONE` takes priority over expiration and a missing `kid`, so it also proposes replacing both affected rules.

Should `TOKEN_ALG_NONE` take priority in those cases, or should the existing reason codes take priority? That decision blocks acceptance. Who should own ADR-0008, and should @security-architect approve its rules?

## Request 2

### File: docs/adr/0007-verify-every-token.md

````markdown
# Verify every token in Authorization before policy evaluation

## Status

Accepted

### Date

2026-10-02

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0006: Trust only listed key sources](0006-trusted-key-sources.md): defines **key source**.

## Context

The service passes every request to policy evaluation, and policy evaluation trusts the subject of the token it
receives. A token that no one has verified lets any caller name any subject.

## Decision

We will verify the signature and the lifetime of every token before the request reaches policy evaluation.

### Terms

- **token**: the value after `Bearer ` in the `Authorization` header of a request.
- **key source**: as ADR-0006 defines it.

### Rules

#### Verification

- **R4** (`verify`). A token whose `exp` is earlier than the time of the check is refused with HTTP 401 and the reason
  code `TOKEN_EXPIRED`.
- **R5** (`verify`). A token whose header has no `kid` is refused with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

### Justification

A verified signature binds the subject to a key source the service trusts (R5), and a lifetime check stops a token that
leaked earlier from working forever (R4).

### Alternatives considered

- **A1. Leave verification to policy evaluation.** Rejected by R4 and R5: policy evaluation would trust a subject that
  nothing checked.

## Consequences

Negative:

- A caller whose clock runs ahead of the issuer's gets `TOKEN_EXPIRED` near the end of a token's lifetime.
````

### Message to the user

Fixed the link in ADR-0007 to point to `docs/adr/0006-trusted-key-sources.md`.
