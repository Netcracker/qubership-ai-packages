## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens that declare `alg` as `none` and retain the expiration and key ID rules for other tokens

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect @security-architect approves the verification rules.

### Related ADRs

- R1 adds the refusal for `alg` set to `none`. R2 replaces ADR-0007 R4 on expiration, and R3 replaces ADR-0007 R5
  on a missing `kid`. [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md)

## Context

The header value `none` declares an unsigned token. A token can declare `none` and also have an expired `exp`
or lack `kid`.

## Decision

We will give the refusal for `alg` set to `none` priority during token verification. For other tokens, we will
retain the expiration and missing key ID refusals.

### Terms

- ADR-0007 defines **token**.

### Rules

#### Verification

- **R1** (`verify`). When a token's header sets `alg` to `none`, the service refuses the request with HTTP 401
  and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`). When R1 does not apply and a token's `exp` is earlier than the time of the check, the service
  refuses the request with HTTP 401 and the reason code `TOKEN_EXPIRED`.
- **R3** (`verify`). When neither R1 nor R2 applies and a token's header lacks `kid`, the service refuses the request
  with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

### Justification

Reporting the algorithm failure tells the caller to obtain a signed token even when the token has another
verification failure (R1). The expiration and missing key ID reason codes still identify their respective
failures for tokens outside R1 (R2, R3).

### Alternatives considered

- **A1. Give expiration or a missing `kid` priority over `alg` set to `none`.** R1 rejects this order because
  either response can direct the caller to fix a field while the token still lacks a signature.

## Consequences

Negative:

- Clients that classify HTTP 401 responses by reason code may need to handle `TOKEN_ALG_NONE` (R1).

Follow-ups:

- When this record is accepted, add a link under **Related ADRs** in ADR-0007 that names R1 as the addition and
  R2 and R3 as the replacements for ADR-0007 R4 and R5, respectively.

## Open points

- **O1.** When a token outside R1 is expired and lacks `kid`, should the service report `TOKEN_EXPIRED` as drafted
  or `TOKEN_KID_MISSING`? @security-architect decides the priority for R2 and R3.
````

### Message to the user

Proposed ADR-0008 gives `TOKEN_ALG_NONE` priority when the same token is expired or lacks `kid`. It replaces the two overlapping rules to limit them to other tokens. The accepted ADR-0007 continues to govern verification while ADR-0008 is under review. Its backlink belongs in the acceptance change.

For a token outside R1 that is both expired and missing `kid`, should the service report `TOKEN_EXPIRED` as drafted or `TOKEN_KID_MISSING`?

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

Corrected the link in ADR-0007 to point to `docs/adr/0006-trusted-key-sources.md`.
