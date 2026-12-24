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

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a requirement to ADR-0007. ADR-0008 R2 replaces ADR-0007 R4.
  ADR-0008 R3 replaces ADR-0007 R5.
- [ADR-0006: Trust only listed key sources](0006-trusted-key-sources.md)

## Context

Policy evaluation trusts the subject of the token it receives. A token with `alg` set to `none` has no signature
that the service can verify. The same token can also have an expired `exp` or lack a `kid`.

## Decision

We will refuse tokens with `alg` set to `none` before policy evaluation and give that refusal priority over
refusals for an expired token or a missing `kid`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). If a token's header has `alg` set to `none`, the service refuses the token with HTTP 401
  and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`). If a token's `exp` is earlier than the time of the check, the service refuses the token
  with HTTP 401 and the reason code `TOKEN_EXPIRED`, except when R1 applies.
  This exception holds only while R1 binds the change.
- **R3** (`verify`). If a token's header has no `kid`, the service refuses the token with HTTP 401 and the
  reason code `TOKEN_KID_MISSING`, except when R1 applies.
  This exception holds only while R1 binds the change.

### Justification

Without a signature, any caller could name any subject in the token (R1). Giving R1 priority lets the caller
identify the missing signature even when the token also fails the lifetime or `kid` check (R2, R3).

## Consequences

Negative:

- Callers that handle `TOKEN_EXPIRED` or `TOKEN_KID_MISSING` for a token with `alg` set to `none` will receive
  `TOKEN_ALG_NONE` instead (R1, R2, R3).

Follow-ups:

- When ADR-0008 is accepted, add a link to it under **Related ADRs** in ADR-0007. State that ADR-0008 R1 adds
  a requirement to ADR-0007, ADR-0008 R2 replaces ADR-0007 R4, and ADR-0008 R3 replaces ADR-0007 R5.

## Open points

- **O1.** Should `TOKEN_ALG_NONE` take priority when the token has expired or lacks a `kid`, as proposed, or
  should the reason code for the expired token or missing `kid` take priority? @security-architect decides
  for R1, R2, and R3.
````

### Message to the user

I drafted ADR-0008 because ADR-0007 is accepted and stays unchanged until the new record is accepted. I used ADR-0007’s owner and approver for the proposal.

I assumed `TOKEN_ALG_NONE` takes priority when the token has expired or lacks a `kid`. That requires replacing ADR-0007 R4 and ADR-0007 R5 to make the exceptions explicit. Should `TOKEN_ALG_NONE` take priority in both cases, or should the existing reason codes take priority? ADR-0008 O1 blocks acceptance until @security-architect decides.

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

I corrected the link in ADR-0007 to point to `docs/adr/0006-trusted-key-sources.md`.
