## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens with `alg` set to `none` and define the precedence of refusal reasons

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): adds R1,
  replaces ADR-0007 R4 with R2, and replaces ADR-0007 R5 with R3.

## Context

The `none` algorithm provides no cryptographic signature. A token with this algorithm can also be expired or
have no `kid` in its header.

## Decision

We will refuse tokens with `alg` set to `none` and give this refusal reason precedence over the reasons for
expiration and a missing `kid`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose header has `alg` set to `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401
  and the reason code `TOKEN_EXPIRED` unless R1 applies.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING` unless R1 or R2 applies.

### Justification

Refusing tokens with `alg` set to `none` prevents unsigned tokens from reaching policy evaluation (R1).
A distinct reason code lets callers identify the unsupported algorithm even when other verification checks
would also fail (R1, R2, R3).

### Alternatives considered

- **A1. Give expiration or missing `kid` precedence over the algorithm check.** Rejected by R1 because the
  resulting reason code would conceal the unsupported algorithm.

## Consequences

Negative:

- Callers that rely on the reason codes for expiration or a missing `kid` may need to handle a different
  reason code when the token also fails R1.

Follow-ups:

- On acceptance, add a link to ADR-0008 under **Related ADRs** in ADR-0007, identifying the added requirement
  and both replaced rules.

## Open points

- **O1.** Should expiration or a missing `kid` take precedence when both conditions apply and R1 does not?
  R2 and R3 assume expiration takes precedence. @security-architect decides.
````

### Message to the user

I propose ADR-0008 as an amendment to the accepted ADR-0007, whose existing rules remain binding until the amendment is accepted.

The new requirement overlaps with the expiration and missing `kid` rules. ADR-0008 therefore adds one requirement and provides two replacement rules to resolve those conflicts.

For a token that is both expired and missing `kid`, where R1 does not apply, should `TOKEN_EXPIRED` or `TOKEN_KID_MISSING` take precedence? The draft assumes `TOKEN_EXPIRED`.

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

Corrected the link to `0006-trusted-key-sources.md` in ADR-0007. The accepted record permits this editorial correction.
