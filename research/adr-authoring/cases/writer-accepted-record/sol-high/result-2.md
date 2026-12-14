## Request 1

### File: docs/adr/0008-report-token-verification-failures.md

````markdown
# Report token verification failures before policy evaluation

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect, approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md).
  This record adds R1. R2 replaces ADR-0007 R4, and R3 replaces ADR-0007 R5.

## Context

The value `none` in a token's `alg` header field denotes an unsigned token. The same token can have an expired
`exp` and omit `kid`.

## Decision

We will refuse requests with tokens that declare `alg` as `none` and specify which reason code the service returns
when that condition, expiration, or a missing `kid` overlap.

### Terms

- A **token** has the meaning defined in ADR-0007.

### Rules

#### Verification

- **R1** (`verify`). If the token in a request's `Authorization` header has `alg` set to `none` in the token header,
  the service refuses the request with HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`). If the token in a request's `Authorization` header has an `exp` earlier than the time of the
  check and R1 does not apply, the service refuses the request with HTTP 401 and the reason code `TOKEN_EXPIRED`.
- **R3** (`verify`). If the token in a request's `Authorization` header has no `kid` in the token header and neither
  R1 nor R2 applies, the service refuses the request with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

### Justification

An unsigned token carries no signature to verify. A distinct reason code identifies that failure even when the
token also fails another verification check (R1). The proposed order reports expiration before a missing `kid`
because replacing the expired token is necessary even if it has a key identifier (R2, R3).

### Alternatives considered

- **A1. Report expiration or a missing `kid` ahead of `alg` set to `none`.** R1 rejects this option because
  either reason code would conceal that the token is unsigned.

## Consequences

**Negative**

- A caller that submits a token with several failures may need more than one attempt to discover all of them
  because each response identifies the failure that takes precedence (R1, R2, R3).

**Follow-ups**

- On acceptance, add a link from ADR-0007 to this record. Identify R1 as the addition and R2 and R3 as the
  replacements for ADR-0007 R4 and R5, respectively.

## Open points

- **O1.** When R1 does not apply and a token is both expired and missing `kid`, should the service return
  `TOKEN_EXPIRED` as drafted or `TOKEN_KID_MISSING`? @security-architect decides. The answer affects R2 and R3.
````

### Message to the user

Proposed ADR-0008 records the new requirement. Its `TOKEN_ALG_NONE` response takes precedence over the expiration and missing-`kid` responses, so the proposal also includes replacements for ADR-0007 R4 and R5. ADR-0007 gets its backlink when ADR-0008 is accepted.

I carried over `@security-architect` as the proposed owner and approver. Is that correct? When the `alg` rule does not apply and a token is both expired and missing `kid`, should the service return `TOKEN_EXPIRED` as drafted or `TOKEN_KID_MISSING`?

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

The corrected link in ADR-0007 points to `docs/adr/0006-trusted-key-sources.md`.
