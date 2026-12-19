## Request 1

### File: docs/adr/0008-token-verification-failure-reasons.md

````markdown
# Specify reasons for token verification failures

## Status

Proposed

### Owner

TBD

### Participants and approvers

- TBD

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): R1
  adds a requirement; R2 replaces ADR-0007 R4; R3 replaces ADR-0007 R5.

## Context

A token with `alg` set to `none` has no signature. A token can also meet more than one verification failure
condition, so the conditions can call for different reason codes for the same token.

## Decision

We will specify the reason returned for a token with `alg` set to `none` and the precedence of that reason over
the expiration and missing-key-ID reasons.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification failure reasons

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `alg` is not `none` and whose `exp` is earlier than the
  time of the check with HTTP 401 and the reason code `TOKEN_EXPIRED`.
- **R3** (`verify`). The service refuses a token whose `alg` is not `none`, whose header has no `kid`, and whose
  `exp` is not earlier than the time of the check or is absent, with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

### Justification

Refusing `none` prevents a token without a signature from reaching policy evaluation (R1). The precedence in
R1–R3 gives one reason code when the stated failure conditions overlap.

### Alternatives considered

- **A1. Accept a token with `alg` set to `none`.** Rejected by R1: the token has no signature to verify.

## Consequences

Negative:

- A caller that sends a token with `alg` set to `none` receives `TOKEN_ALG_NONE`, including when the token is
  expired or has no `kid` (R1). This identifies the unsigned token.

Follow-ups:

- When this record is accepted, add a line to ADR-0007's Related ADRs naming R1 as an addition and R2 and R3
  as replacements for ADR-0007 R4 and R5.

## Open points

- **O1.** Should the security architect choose `TOKEN_ALG_NONE` over the expiration and missing-key-ID reasons
  when their conditions overlap, as R1–R3 assume, or should another reason take precedence?
- **O2.** Should the security architect choose `TOKEN_EXPIRED` over `TOKEN_KID_MISSING` when both conditions
  hold, as R2 and R3 assume, or should the missing-key-ID reason take precedence?
````

### Message to the user

ADR-0007 is accepted, so it stays unchanged. ADR-0008 proposes the added requirement and replacements for the two rules whose reason codes can conflict with it.

Who should own ADR-0008, and who are its participants and approvers? Please also decide the precedence questions in O1 and O2. The repository facts do not include ADR-0006’s rules, so those rules still need to be checked for overlapping cases before acceptance.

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
