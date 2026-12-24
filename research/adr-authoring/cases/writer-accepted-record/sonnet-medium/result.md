## Request 1

### File: docs/adr/0008-refuse-alg-none.md

````markdown
# Refuse a token whose `alg` is `none`

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): adds
  ADR-0008 R1.

## Context

RFC 7518, section 3.6, defines the `alg` value `none` for a token that has no signature. Anyone can write such a token
and name any subject in it.

## Decision

We will refuse every token whose header declares that it has no signature.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Algorithm

- **R1** (`verify`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.

## Consequences

Follow-ups:

- Once this record is accepted, add to ADR-0007, under **Related ADRs**, that this record adds ADR-0008 R1.

## Open points

- **O1.** Which reason code does a token with the `alg` value `none` get when it is also expired or has no `kid`?
  ADR-0007 R4 and ADR-0007 R5 require other codes for those cases. This draft assumes that `TOKEN_ALG_NONE` wins, which
  requires replacing ADR-0007 R4 and ADR-0007 R5 when this record is accepted. The other answer is that ADR-0008 R1
  yields to ADR-0007 R4 and ADR-0007 R5. @security-architect decides. Affects ADR-0008 R1.
````

### Message to the user

I put the requirement in a new `Proposed` record, ADR-0008, as ADR-0008 R1. ADR-0007 is accepted, so it stays as it is. It gets a backlink once ADR-0008 is accepted.

Questions for you:

1. **Which reason code wins (ADR-0008 O1)?** A token with `alg` `none` may well have no `kid`, so ADR-0007 R5 would require `TOKEN_KID_MISSING` for it. I assumed `TOKEN_ALG_NONE` wins.
2. **If it does win, should I draft ADR-0009?** It would replace ADR-0007 R4 and ADR-0007 R5 with versions that except tokens covered by ADR-0008 R1. ADR-0008 and ADR-0009 would have to be accepted together, because until then the old rules conflict with ADR-0008 R1.
3. **Who owns and approves ADR-0008?** I left placeholders. If it's @security-architect, as for ADR-0007, I'll fill that in.
4. **Should other spellings such as `None` or `NONE` get the same refusal?** ADR-0008 R1 covers only `none`. ADR-0007 has no numbered rule that refuses a bad or missing signature, although its Decision says signatures are verified. A rule for that is worth adding in its own record.

I also noticed that ADR-0007's link to ADR-0006 is broken. I didn't change it as part of this request.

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

I fixed the link in ADR-0007: it now points to `0006-trusted-key-sources.md`. Nothing else changed. This is an editorial fix that changes no rule, so the accepted record can take it directly.
