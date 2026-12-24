## Request 1

### File: docs/adr/0008-refuse-unsigned-tokens.md

````markdown
# Refuse unsigned, expired, and keyless tokens

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a requirement to ADR-0007. ADR-0008 R2 replaces ADR-0007 R4, and ADR-0008 R3 replaces ADR-0007 R5.

## Context

A token with `alg` set to `none` has no signature to verify. A token can also meet more than one refusal condition,
so the reason code depends on which condition takes precedence.

## Decision

We will refuse tokens with `alg` set to `none` and define the precedence of the refusal conditions for unsigned,
expired, and keyless tokens.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). Except where R1 applies, the service refuses a token whose `exp` is earlier than the time of the
  check with HTTP 401 and the reason code `TOKEN_EXPIRED`.
- **R3** (`verify`). Except where R1 or R2 applies, the service refuses a token whose header has no `kid` with HTTP 401
  and the reason code `TOKEN_KID_MISSING`.

### Justification

A token with `alg` set to `none` cannot bind its subject to a signing key (R1).

## Consequences

Follow-ups:

- When this record is accepted, add a line under Related ADRs in ADR-0007 identifying the requirement added by
  ADR-0008 R1 and the replacements of ADR-0007 R4 and ADR-0007 R5 by ADR-0008 R2 and ADR-0008 R3.

## Open points

- **O1.** Should `TOKEN_ALG_NONE` take precedence when a token is also expired or lacks `kid`, or should one of the
  other reason codes take precedence? The security architect decides; this affects R1, R2, and R3.
- **O2.** When a token is both expired and missing `kid`, should `TOKEN_EXPIRED` take precedence as R2 and R3 assume,
  or should `TOKEN_KID_MISSING` take precedence? The security architect decides; this affects R2 and R3.
````

### Message to the user

ADR-0008 proposes the new requirement. ADR-0007 stays accepted and unchanged while the new record is proposed. The replacement rules preserve its expiration and missing-`kid` requirements while defining precedence.

Who should own and approve ADR-0008? For a token with `alg` set to `none` that is also expired or missing `kid`, which reason code should take precedence? For a token that is both expired and missing `kid`, should `TOKEN_EXPIRED` or `TOKEN_KID_MISSING` take precedence?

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

Corrected the ADR-0006 link in ADR-0007.
