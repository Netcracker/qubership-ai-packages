## Request 1

### File: docs/adr/0008-token-verification-failure-reasons.md

````markdown
# Return specific reasons for token verification failures

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  adds R1 and replaces R4 and R5 with R2 and R3, respectively.

## Context

Policy evaluation trusts the subject of the token it receives. A token with `alg` set to `none` has no signature
to verify. A token can also meet more than one verification failure condition.

## Decision

We will return a specific reason for each of the token verification failures covered by this record.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification failures

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401 and
  the reason code `TOKEN_EXPIRED`, unless R1 applies.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`, unless R1 or R2 applies.

### Justification

Refusing `alg: none` prevents an unsigned token from passing as a token with a verified signature (R1). The lifetime
check limits the use of a leaked token (R2), and the `kid` check supports identifying a key source (R3).

### Alternatives considered

- **A1. Accept a token with `alg` set to `none`.** Rejected by R1 because the token has no signature to verify.

## Consequences

Negative:

- A caller that sends an unsigned token receives a refusal even if the caller intended to use it without a signature
  (R1). This preserves signature verification before policy evaluation.

Follow-ups:

- When this record is accepted, add a line to ADR-0007 naming R1 as an addition and R2 and R3 as replacements for
  ADR-0007 R4 and R5.

## Open points

- **O1.** Should `TOKEN_ALG_NONE` take precedence over both `TOKEN_EXPIRED` and `TOKEN_KID_MISSING`, and should
  `TOKEN_EXPIRED` take precedence over `TOKEN_KID_MISSING`? R1, R2, and R3 assume that order. The security architect
  decides whether to keep it or use another order.
````

### Message to the user

ADR-0007 stays unchanged because it is accepted. ADR-0008 proposes the new requirement and replaces ADR-0007 R4 and R5 so that overlapping failure conditions can have one reason code. It remains proposed until the precedence question is settled.

Who should own ADR-0008? Should the precedence order be `TOKEN_ALG_NONE`, then `TOKEN_EXPIRED`, then `TOKEN_KID_MISSING`, or should a different order apply?

ADR-0006 was not available to inspect. Its rules should be checked for overlapping cases before ADR-0008 is accepted.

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

Fixed the ADR-0006 link in ADR-0007.
