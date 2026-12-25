## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens whose `alg` is `none`

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a requirement; ADR-0008 R2 replaces ADR-0007 R4; ADR-0008 R3 replaces ADR-0007 R5.

## Context

A token whose `alg` is `none` has no signature to verify.

## Decision

We will refuse tokens whose `alg` is `none` and retain the expiration and key ID checks for other tokens.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401 and the
  reason code `TOKEN_EXPIRED`. This rule does not apply to a token covered by R1 while R1 binds the change.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`. This rule does not apply to a token covered by R1 while R1 binds the change.

### Justification

Refusing a token whose `alg` is `none` prevents an unsigned token from reaching policy evaluation (R1).

## Consequences

Follow-ups:

- When this record is accepted, add a backlink to it under ADR-0007's Related ADRs, naming the additions and
  replacements.

## Open points

- **O1.** Does a program match the reason code `TOKEN_ALG_NONE`? If it does, R1 retains the code as part of the
  interface. If it does not, the approver should decide whether the code belongs in the decision. This point affects R1.
- **O2.** Should `TOKEN_ALG_NONE` take precedence when a token also has an expired `exp` or no `kid`, as R1, R2, and
  R3 assume, or should another reason code take precedence? The approver decides. This point affects R1, R2, and R3.
````

### Message to the user

ADR-0008 proposes the requirement. ADR-0007 stays unchanged while ADR-0008 is proposed; on acceptance, ADR-0007 needs a backlink.

Who owns and approves ADR-0008? Does a program match `TOKEN_ALG_NONE`? Should that code take precedence when the token is also expired or lacks `kid`?

The existing expiration and missing-`kid` rules also specify different reason codes for a token that meets both conditions. Which code should take precedence in that case?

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

The link in ADR-0007 now points to `0006-trusted-key-sources.md`.
