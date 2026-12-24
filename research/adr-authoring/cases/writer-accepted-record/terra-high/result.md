## Request 1

### File: docs/adr/0008-refuse-unsigned-tokens.md

````markdown
# Refuse unsigned tokens and preserve token verification rules

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a requirement to ADR-0007; ADR-0008 R2 replaces ADR-0007 R4; ADR-0008 R3 replaces ADR-0007 R5.

## Context

A token whose `alg` is `none` has no signature to verify. A token can also meet more than one refusal condition.

## Decision

We will refuse tokens whose `alg` is `none` and retain the expiration and key identifier checks for other tokens.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). Unless R1 applies, the service refuses a token whose `exp` is earlier than the time of the check
  with HTTP 401 and the reason code `TOKEN_EXPIRED`.
- **R3** (`verify`). Unless R1 or R2 applies, the service refuses a token whose header has no `kid` with HTTP 401 and
  the reason code `TOKEN_KID_MISSING`.

### Justification

A token without a signature cannot bind its subject to a trusted key source (R1).

## Consequences

Follow-ups:

- When this record is accepted, add a line to ADR-0007 under Related ADRs identifying ADR-0008 R1 as an addition,
  ADR-0008 R2 as the replacement for ADR-0007 R4, and ADR-0008 R3 as the replacement for ADR-0007 R5.

## Open points

- **O1.** For a token whose `alg` is not `none`, whose `exp` is earlier than the time of the check, and whose header
  has no `kid`, should the service return `TOKEN_EXPIRED` as R2 and R3 assume, or `TOKEN_KID_MISSING`? The security
  architect decides; the answer affects R2 and R3.
````

### Message to the user

ADR-0007 remains accepted and unchanged while ADR-0008 is proposed. The new record replaces its expiration and missing-key rules so that `TOKEN_ALG_NONE` takes precedence when conditions overlap.

Who owns and approves ADR-0008? For a token that is both expired and missing `kid`, should the service return `TOKEN_EXPIRED` or `TOKEN_KID_MISSING`? The draft assumes `TOKEN_EXPIRED`; that question blocks acceptance.

ADR-0006 was not available to inspect, so its rules still need a precedence check against the proposal.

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
