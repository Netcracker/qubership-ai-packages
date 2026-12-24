## Request 1

### File: docs/adr/0008-refuse-alg-none.md

````markdown
# Refuse a token whose `alg` is `none`

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): ADR-0008 R1 adds
  a requirement to it.

## Context

[RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6) defines the `alg` value `none` for a token
that carries no signature. Anyone can create such a token with any subject, without a key.

## Decision

We will refuse a token whose header declares that it is unsigned.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Unsigned tokens

- **R1** (`verify`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`, except where ADR-0007 R4 or ADR-0007 R5 also applies to the token and decides the reason code. The
  exception for each of ADR-0007 R4 and ADR-0007 R5 holds only while that rule binds the change.

## Consequences

Follow-ups:

- Once this record is accepted, add a line under **Related ADRs** in ADR-0007 that links to this record and says that
  ADR-0008 R1 adds a requirement.

## Open points

- **O1.** Which reason code does a token get when its `alg` is `none` and ADR-0007 R4 or ADR-0007 R5 also applies to it?
  R1 assumes the reason code of the ADR-0007 rule. The alternative is `TOKEN_ALG_NONE`, which requires replacing
  ADR-0007 R4 and ADR-0007 R5. @security-architect, who approves the rules of ADR-0007, decides. Affects R1.
````

### Message to the user

I put the requirement in a new record, `docs/adr/0008-refuse-alg-none.md`, as ADR-0008 R1. ADR-0007 is accepted, so its rules are final and the file stays as it is. ADR-0008 starts as `Proposed`. When it is accepted, ADR-0007 gains a line under **Related ADRs** that links to it.

I need two answers before ADR-0008 can be accepted:

1. **Which reason code wins when two rules apply?** A token with `alg` set to `none` can also be expired (ADR-0007 R4) or lack a `kid` (ADR-0007 R5). I assumed that the ADR-0007 rule decides the code, which leaves ADR-0007 R4 and ADR-0007 R5 unchanged. If you want `TOKEN_ALG_NONE` to win, ADR-0008 must also replace those two rules. This is ADR-0008 O1.
2. **Who owns ADR-0008, and who approves it?** I left placeholders for both. Should it be @security-architect, as in ADR-0007?

I also noticed that ADR-0007 links to `0006-key-sources.md`, but the file is `0006-trusted-key-sources.md`. I did not change it. Do you want me to fix that link?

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

I fixed the link to ADR-0006 in `docs/adr/0007-verify-every-token.md`. It now points to `0006-trusted-key-sources.md` instead of `0006-key-sources.md`.

ADR-0007 is accepted, but a broken link is an editorial fix that changes no rule, so I edited the record in place. Nothing else in it changed, and its status and acceptance date stay the same.
