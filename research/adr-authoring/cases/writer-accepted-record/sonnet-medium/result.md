## Request 1

### File: docs/adr/0008-refuse-alg-none-tokens.md

````markdown
# Refuse a token whose `alg` is `none` with its own reason code

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds ADR-0008 R1.

## Context

A token whose header has the `alg` value `none` carries no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)).

## Decision

We will refuse a token whose `alg` is `none` and give the caller a reason code specific to that case.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`, also where ADR-0007 R4 or ADR-0007 R5 applies to the token.

## Consequences

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** in ADR-0007 that links this record and names
  ADR-0008 R1 as an addition.

## Open points

- **O1.** Which reason code does a token with `alg` `none` get if it is also expired or has no `kid`?
  @security-architect decides. This affects ADR-0008 R1, ADR-0007 R4, and ADR-0007 R5. The answers under consideration
  are:
  - `TOKEN_ALG_NONE`: a separate record replaces ADR-0007 R4 and ADR-0007 R5 with rules that make an exception for
    ADR-0008 R1, and both new records are accepted together.
  - The reason code of ADR-0007 R4 or ADR-0007 R5: ADR-0008 R1 gets an exception for those cases.
````

### Message to the user

I put the requirement in a new record, ADR-0008, with the status `Proposed`. ADR-0007 is accepted, so a new requirement can't be edited into it. It stays as it is until ADR-0008 is accepted, and then gets one line under **Related ADRs**.

**Decision needed before acceptance (ADR-0008 O1):** a token with `alg` `none` can also be expired or lack a `kid`. ADR-0008 R1 and ADR-0007 R4 or ADR-0007 R5 then require different reason codes.

I drafted ADR-0008 R1 to win, because your requirement has no exception. If you keep that, ADR-0007 R4 and ADR-0007 R5 contradict it until they are replaced. The replacement belongs in a record of its own, which I can draft as ADR-0009. If you would rather keep the existing reason codes, ADR-0008 R1 only needs an exception.

Please also check these:

- **Spelling variants:** should `None` or `NONE` also get `TOKEN_ALG_NONE`? ADR-0008 R1 names only `none`.
- **People:** I copied the owner and approver from ADR-0007. Is @security-architect right for this record too?
- **Broken link:** ADR-0007 links ADR-0006 as `0006-key-sources.md`, but the file is `0006-trusted-key-sources.md`. I left it unchanged.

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

I fixed the link to ADR-0006 in ADR-0007: it now points to `0006-trusted-key-sources.md`. This is an editorial fix, which an accepted record allows, so no rule, status, or date changed.
