## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse tokens with `alg` set to `none` in `Authorization`

## Status

Proposed

### Owner

<owner's GitHub account>

### Participants and approvers

- <role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md):
  ADR-0008 R1 adds a refusal for `alg` set to `none`. ADR-0008 R2 replaces ADR-0007 R4.
  ADR-0008 R3 replaces ADR-0007 R5.

## Context

A caller can put any subject in a token with `alg` set to `none`. Without a signature, the service has no way to
verify that a trusted key source issued the token.

## Decision

We will refuse tokens with `alg` set to `none` and report that reason even when the token has expired or its header
has no `kid`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). If the header of a token in `Authorization` has `alg` set to `none`, the service refuses the
  token with HTTP 401 and the reason code `TOKEN_ALG_NONE`.
- **R2** (`verify`). If a token in `Authorization` has an `exp` earlier than the time of the check and its header
  does not have `alg` set to `none`, the service refuses the token with HTTP 401 and the reason code `TOKEN_EXPIRED`.
- **R3** (`verify`). If the header of a token in `Authorization` has no `kid` and does not have `alg` set to `none`,
  the service refuses the token with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

### Justification

A caller can supply a new `exp` or add a `kid` without signing the token. Reporting `TOKEN_ALG_NONE` identifies the
reason the service would still refuse the token after either change (R1, R2, R3).

## Consequences

Follow-ups:

- When ADR-0008 is accepted, add a link to it under **Related ADRs** in ADR-0007. State that ADR-0008 R1 adds a refusal
  for `alg` set to `none`, ADR-0008 R2 replaces ADR-0007 R4, and ADR-0008 R3 replaces ADR-0007 R5.
````

### Message to the user

ADR-0007 stays as it is. I drafted the new requirement as ADR-0008 R1 because ADR-0007 is already accepted.

I read your request to mean that `TOKEN_ALG_NONE` takes precedence even when the token has expired or lacks `kid`. To give those cases one reason code, ADR-0008 R2 replaces ADR-0007 R4 and ADR-0008 R3 replaces ADR-0007 R5 upon acceptance.

Should `@security-architect` own ADR-0008 and approve its rules, as for ADR-0007? If someone else should fill either role, who?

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

I fixed the link in ADR-0007. It now points to `docs/adr/0006-trusted-key-sources.md`.
