## Request 1

### File: docs/adr/0008-refuse-unsigned-tokens.md

````markdown
# Refuse unsigned tokens and distinguish verification failures

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): R1 adds a
  requirement; R2 replaces ADR-0007 R4; R3 replaces ADR-0007 R5.

## Context

A token with `alg` set to `none` has no signature. A token can also meet more than one condition that causes
verification to fail.

## Decision

We will refuse tokens with `alg` set to `none` and distinguish that failure from the lifetime and key identifier
failures.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification failures

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401 and
  the reason code `TOKEN_EXPIRED`, except when R1 applies.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`, except when R1 or R2 applies.

### Justification

A token with no signature cannot bind its subject to a trusted key source (R1). Distinct reason codes identify the
verification failure returned to the caller (R1, R2, R3).

### Alternatives considered

- **A1. Accept a token with `alg` set to `none`.** Rejected by R1: the token has no signature to verify.

## Consequences

Negative:

- Callers that send tokens with `alg` set to `none` receive a distinct reason code (R1).

Follow-ups:

- When this record is accepted, add a line to ADR-0007 under **Related ADRs** naming R1 as an addition and R2 and R3
  as replacements for ADR-0007 R4 and R5, respectively.

## Open points

- **O1.** For a token that is both expired and missing `kid`, should expiration or the missing `kid` take precedence?
  R2 and R3 assume expiration takes precedence. The security architect decides.
````

### Message to the user

ADR-0007 is accepted, so it stays as it is. The proposed ADR adds the requested reason code and replaces the two existing rules because a token can satisfy more than one failure condition.

The draft gives `TOKEN_ALG_NONE` precedence for every token with `alg` set to `none`. It assumes expiration takes precedence over a missing `kid` in the remaining cases. Should expiration or the missing `kid` take precedence? Who should own and approve ADR-0008?

The contents of ADR-0006 and the service code were not provided, so the draft’s layer assignment and any additional overlapping rules need verification.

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

The ADR-0006 link now points to `0006-trusted-key-sources.md`.
