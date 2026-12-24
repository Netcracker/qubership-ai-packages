## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens with `alg` set to `none`

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <participants and approvers>

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a requirement to ADR-0007; ADR-0008 R2 replaces ADR-0007 R4; ADR-0008 R3 replaces ADR-0007 R5.

## Context

A token with `alg` set to `none` has no signature to verify. ADR-0007 also specifies responses for expired tokens and
tokens whose headers lack `kid`; a token can meet more than one of these conditions.

## Decision

We will refuse tokens with `alg` set to `none` and preserve the existing checks for expiration and missing key IDs.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). The service refuses a token whose `alg` is `none` with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.
- **R2** (`verify`). The service refuses a token whose `exp` is earlier than the time of the check with HTTP 401 and
  the reason code `TOKEN_EXPIRED`. The exception for a token covered by R1 holds only while R1 binds the change.
- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`. The exception for a token covered by R1 holds only while R1 binds the change.

### Justification

Refusing `alg: none` prevents an unsigned token from reaching policy evaluation (R1).

## Consequences

Follow-ups:

- When this record is accepted, add a backlink to it under ADR-0007's Related ADRs, naming ADR-0008 R1 as an addition
  and ADR-0008 R2 and ADR-0008 R3 as replacements for ADR-0007 R4 and ADR-0007 R5, respectively.

## Open points

- **O1.** For a token that is expired and whose header has no `kid`, which reason code takes precedence:
  `TOKEN_EXPIRED` or `TOKEN_KID_MISSING`? The security architect decides; this affects R2 and R3.
````

### Message to the user

ADR-0008 proposes the new requirement. ADR-0007 remains accepted and unchanged until ADR-0008 is accepted. The proposed record replaces ADR-0007 R4 and ADR-0007 R5 so that `TOKEN_ALG_NONE` takes precedence when their conditions overlap with `alg: none`.

Who will own ADR-0008, and who will participate and approve it? For a token that is both expired and missing `kid`, should `TOKEN_EXPIRED` or `TOKEN_KID_MISSING` take precedence?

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
