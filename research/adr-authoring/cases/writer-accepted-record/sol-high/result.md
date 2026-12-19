## Request 1

### File: docs/adr/0008-refuse-unsigned-tokens.md

````markdown
# Refuse tokens with `alg` set to `none` and define verification failure precedence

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

The algorithm `none` denotes a token without a cryptographic signature. A token can declare this algorithm and also
be expired or lack a `kid` header field.

## Decision

We will refuse tokens with `alg` set to `none` and prioritize verification failures by algorithm, then expiry,
then missing `kid`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose header has `alg` set to `none` with HTTP 401 and the reason
  code `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401
  and the reason code `TOKEN_EXPIRED`. R1 takes precedence where it applies and binds the change.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`. Each of R1 and R2 takes precedence where it applies and binds the change.

### Justification

A token without a cryptographic signature provides no cryptographic proof of its subject's authenticity.
A distinct reason code identifies the unsupported algorithm even when other verification checks fail (R1, R2, R3).

### Alternatives considered

- **A1. Return a lifetime or missing-key-identifier failure for a token whose `alg` is `none`.** R1 rejects this
  option because the caller would receive a reason code that obscures the algorithm failure.

## Consequences

Negative:

- Callers that select recovery actions by reason code may need to handle `TOKEN_ALG_NONE` (R1).

Follow-ups:

- On acceptance, add a reciprocal link under Related ADRs in ADR-0007 identifying the addition of R1 and the
  replacements for ADR-0007 R4 and ADR-0007 R5.

## Open points

- **O1.** @security-architect decides whether R1 takes precedence over R2 and R3 when their refusal conditions
  overlap. The proposal gives R1 precedence. The alternatives give precedence to expiry or missing `kid`.
- **O2.** @security-architect decides whether expiry or missing `kid` takes precedence when both conditions apply
  and R1 does not apply. The proposal gives expiry precedence (R2, R3).
````

### Message to the user

I propose ADR-0008 because the ADR-authoring skill treats accepted records as immutable. ADR-0007 stays as written until the proposed amendment is accepted.

The new reason code conflicts with ADR-0007 R4 and R5 for tokens that meet multiple refusal conditions. The proposal therefore includes replacements for both rules.

Should `TOKEN_ALG_NONE` take precedence over both existing reason codes? When a token with another algorithm is expired and lacks `kid`, should `TOKEN_EXPIRED` or `TOKEN_KID_MISSING` take precedence?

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

Fixed the link to `0006-trusted-key-sources.md`. This editorial correction is permitted for an accepted ADR.
