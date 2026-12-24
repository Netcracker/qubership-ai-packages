## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens with `alg` set to `none` before policy evaluation

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md).
  ADR-0008 R1 adds a refusal for `alg` set to `none`. ADR-0008 R2 replaces ADR-0007 R4, and ADR-0008 R3 replaces
  ADR-0007 R5.

## Context

Policy evaluation trusts the subject of the token it receives. With `alg` set to `none`, a caller can name any subject
without signing the token.

## Decision

We will refuse tokens that declare no signature algorithm before the request reaches policy evaluation.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). If the header of the token in `Authorization` sets `alg` to `none`, the service refuses the
  request with HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`). If the `exp` of the token in `Authorization` is earlier than the time of the check, the service
  refuses the request with HTTP 401 and the reason code `TOKEN_EXPIRED`. R1 takes precedence over R2.
- **R3** (`verify`). If the header of the token in `Authorization` has no `kid`, the service refuses the request with
  HTTP 401 and the reason code `TOKEN_KID_MISSING`. R1 takes precedence over R3.

### Justification

A caller can supply a `kid` and a future `exp` without signing the token. Refusing the request on the basis of `alg`
keeps the unsigned subject out of policy evaluation (R1).

## Consequences

Follow-ups:

- On acceptance, add a line under **Related ADRs** in `docs/adr/0007-verify-every-token.md` linking to ADR-0008 and
  naming the addition and both replacements.

## Open points

- **O1.** Should `TOKEN_ALG_NONE` take precedence when the token is also expired, lacks `kid`, or both? The proposal
  gives R1 precedence in all three cases. The alternative is to retain the reason code for the other failure in each
  overlapping case. The security architect decides. The answer affects R1, R2, and R3.
````

### Message to the user

ADR-0007 stays as it is while ADR-0008 is proposed. I put the new requirement in ADR-0008 R1. The proposal also replaces the two rules that can prescribe a different reason code for the same token.

Should `TOKEN_ALG_NONE` take precedence when the token is also expired, lacks `kid`, or both? I assumed it should in all three cases.

I carried over the owner and approver from ADR-0007. Should @security-architect own ADR-0008 and approve its rules?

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

The link in ADR-0007 now points to `docs/adr/0006-trusted-key-sources.md`.
