## Request 1

### File: docs/adr/0008-verify-token-failure-precedence.md

````markdown
# Verify tokens before policy evaluation

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): R1 adds a
  requirement; R2 replaces R4, and R3 replaces R5.

## Context

A token can have `alg` set to `none`, be expired, and have no `kid` at the same time. These conditions can lead to
different reason codes.

## Decision

We will verify tokens before policy evaluation and define which reason code takes precedence when a token meets more
than one refusal condition.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401 and
  the reason code `TOKEN_EXPIRED`, unless the token's `alg` is `none` and R1 binds the change.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`, unless the token's `alg` is `none` and R1 binds the change, or its `exp` is earlier than the
  time of the check and R2 binds the change.

### Justification

A token with `alg` set to `none` has no signature to verify, so accepting it would let a caller provide an unverified
subject (R1). The precedence rules give a single reason code when refusal conditions overlap (R1, R2, R3).

### Alternatives considered

- **A1. Accept tokens with `alg` set to `none`.** Rejected by R1: the service could not verify a signature on those
  tokens.

## Consequences

Negative:

- A token that meets multiple refusal conditions receives the reason code selected by the precedence rules, which may
  differ from the code a caller receives today (R1, R2, R3).

Follow-ups:

- When this record is accepted, add a line to ADR-0007 under **Related ADRs** identifying R1 as an addition and R2 and
  R3 as replacements for ADR-0007 R4 and R5.

## Open points

- **O1.** Should `TOKEN_ALG_NONE` take precedence over `TOKEN_EXPIRED` and `TOKEN_KID_MISSING`, and should
  `TOKEN_EXPIRED` take precedence over `TOKEN_KID_MISSING`? R1, R2, and R3 assume that order. The security architect
  decides.
````

### Message to the user

ADR-0007 stays unchanged because it is accepted. ADR-0008 proposes the added requirement and replacements for the two existing rules so that overlapping refusal conditions have a single result.

The precedence order needs a decision. Should `TOKEN_ALG_NONE` take precedence over both existing reason codes, and should `TOKEN_EXPIRED` take precedence over `TOKEN_KID_MISSING`? Please also confirm that @security-architect owns and approves ADR-0008.

The repository and ADR-0006 were not available to inspect, so other rules that might affect precedence still need checking.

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

Updated ADR-0007’s link to point to `0006-trusted-key-sources.md`.
