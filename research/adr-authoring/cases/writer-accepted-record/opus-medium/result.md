## Request 1

### File: docs/adr/0008-refuse-alg-none.md

````markdown
# Refuse every token whose `alg` is `none`

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role, GitHub account>: approves the rule.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): ADR-0008 R1
  adds to it.

## Context

A JSON Web Token whose `alg` header parameter is `none` carries no signature
([RFC 7519, section 6](https://www.rfc-editor.org/rfc/rfc7519#section-6)). Any caller can write one that names any
subject.

## Decision

We will refuse every token whose `alg` is `none` and define a reason code for that refusal.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header has `alg` set to `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`, except where ADR-0007 R4 or ADR-0007 R5 applies to the token. The exception for each of those two
  rules holds only while that rule binds the change.

## Consequences

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0007 that links this record and names
  ADR-0008 R1 as added.

## Open points

- **O1.** Which reason code does a token get when its `alg` is `none` and ADR-0007 R4 or ADR-0007 R5 also applies to
  it? R1 assumes that the ADR-0007 rule decides the code. The other answer is `TOKEN_ALG_NONE` in every case, which
  requires replacing ADR-0007 R4 and ADR-0007 R5. The approver of ADR-0007, @security-architect, decides. Affects R1.
````

### Message to the user

I put the requirement in a new record, `docs/adr/0008-refuse-alg-none.md`, as ADR-0008 R1. ADR-0007 is accepted, so its rules are final and the file stays as it is. ADR-0008 starts as `Proposed` and doesn't bind changes until it is accepted. At that point, ADR-0007 gets a line under **Related ADRs** that links back to it.

I need two answers from you:

1. **Which reason code wins when two rules match?** A token with `alg` set to `none` can also be expired (ADR-0007 R4) or have no `kid` (ADR-0007 R5), and each of those rules sets its own code.
   - **ADR-0007's code wins:** this is what I assumed, because it leaves the accepted rules unchanged. The catch is that a token with `alg` set to `none` and no `kid` never gets `TOKEN_ALG_NONE`.
   - **`TOKEN_ALG_NONE` always wins:** if you want this, ADR-0007 R4 and ADR-0007 R5 need replacement rules that exempt these tokens.

   This is ADR-0008 O1, and it blocks acceptance until it is settled.
2. **Who owns ADR-0008, and who approves it?** ADR-0007 has both fields, so I left placeholders for them. Is it @security-architect again?

I also noticed that ADR-0007 links to `0006-key-sources.md`, but the file in the directory is `0006-trusted-key-sources.md`. I didn't change that link. It is an editorial fix that an accepted record allows, so I can make it if you want.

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

I fixed the ADR-0006 link under **Related ADRs** in `docs/adr/0007-verify-every-token.md`. It now points to `0006-trusted-key-sources.md` instead of `0006-key-sources.md`.

Nothing else in the record changed. ADR-0007 is accepted, but a broken link is an editorial fix that changes no rule, so it can be made in place without a new record.
