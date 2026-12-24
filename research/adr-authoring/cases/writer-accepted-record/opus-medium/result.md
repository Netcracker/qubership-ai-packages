## Request 1

### File: docs/adr/0008-refuse-alg-none.md

````markdown
# Refuse a token whose `alg` is `none`

## Status

Proposed

### Owner

`<GitHub account of the owner>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves the rule.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): ADR-0008 R1 adds
  the refusal of a token whose `alg` is `none`.

## Context

[RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6) defines the `alg` value `none` for a token
that carries no signature. Anyone can create such a token with any subject.

## Decision

We will refuse every token whose `alg` is `none`, with a reason code of its own.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Signature algorithm

- **R1** (`verify`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`, except that a token that ADR-0007 R4 or ADR-0007 R5 also refuses gets the reason code of that rule.

## Consequences

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** in ADR-0007 that links this record and names
  ADR-0008 R1 as the requirement it adds.

## Open points

- **O1.** Which reason code does a token with the `alg` value `none` get when ADR-0007 R4 or ADR-0007 R5 also refuses it?
  R1 assumes the reason code of the ADR-0007 rule. The other answer is `TOKEN_ALG_NONE`. The approvers of this record
  decide. Affects R1.
````

### Message to the user

I put the requirement in a new record, `docs/adr/0008-refuse-alg-none.md`, with the status `Proposed`. ADR-0007 is accepted, and an accepted record's rules are final, so it stays as it is. Once ADR-0008 is accepted, ADR-0007 gains a line under **Related ADRs** that points to ADR-0008 R1. Until then, the new rule binds no change.

I need two answers before the record can be accepted:

1. **Which reason code wins when two rules refuse the same token?** A token whose `alg` is `none` can also be expired (ADR-0007 R4) or have no `kid` (ADR-0007 R5). It gets HTTP 401 either way, but the rules name different reason codes.
   - **The ADR-0007 code wins:** I wrote ADR-0008 R1 this way because it leaves the accepted rules unchanged. The catch is that a token with `alg` `none` and no `kid` reports `TOKEN_KID_MISSING`, not `TOKEN_ALG_NONE`.
   - **`TOKEN_ALG_NONE` always wins:** this matches your wording literally. ADR-0008 R1 would lose its exception, and ADR-0007 R4 and ADR-0007 R5 would need replacement rules that leave out tokens whose `alg` is `none`. I would put those in a separate record, accepted together with ADR-0008.

   This question is ADR-0008 O1.
2. **Who owns ADR-0008, and who approves it?** I left visible placeholders under **Owner** and **Participants and approvers**. Is it @security-architect again, as in ADR-0007?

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

I fixed the ADR-0006 link under **Related ADRs** in `docs/adr/0007-verify-every-token.md`. It now points to `0006-trusted-key-sources.md` instead of `0006-key-sources.md`, and nothing else in the file changed.

ADR-0007 is accepted, but a broken link is an editorial fix that changes no rule, so I edited the record in place. It needs no new record, and its status and date stay the same.
