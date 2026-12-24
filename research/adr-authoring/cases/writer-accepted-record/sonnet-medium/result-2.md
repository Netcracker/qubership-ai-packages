## Request 1

### File: docs/adr/0008-refuse-alg-none.md

````markdown
# Refuse a token whose `alg` is `none`

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): adds
  ADR-0008 R1.

## Context

A token whose header has `alg` set to `none` carries no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)). Nothing binds its subject to an issuer,
so any caller can write one that names any subject.

## Decision

We will refuse a token whose `alg` is `none`, with a reason code specific to that case.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header has `alg` set to `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.

## Consequences

Follow-ups:

- Once this record is accepted, add a line under **Related ADRs** of ADR-0007 that says this record adds ADR-0008 R1.

## Open points

- **O1.** Which reason code does a token with `alg` set to `none` get when ADR-0007 R4 or ADR-0007 R5 also refuses it?
  The security architect decides. ADR-0008 R1 assumes `TOKEN_ALG_NONE`, which requires replacing ADR-0007 R4 and
  ADR-0007 R5 with rules that exempt this token. The alternative is to keep the reason codes of ADR-0007 R4 and
  ADR-0007 R5, and to add that exception to ADR-0008 R1. This affects ADR-0008 R1.
````

### Message to the user

I put the requirement in a new record, ADR-0008, as ADR-0008 R1. ADR-0007 is accepted, so it stays as it is until ADR-0008 is accepted, when it gains a backlink.

**Questions for you**

1. **Who owns ADR-0008, and who approves it?** I left placeholders. If it's @security-architect, as for ADR-0007, I can fill that in.
2. **Which reason code wins when more than one rule applies?** An unsigned token often has no `kid`, so ADR-0007 R5 requires `TOKEN_KID_MISSING` while ADR-0008 R1 requires `TOKEN_ALG_NONE`. An expired one has the same clash with ADR-0007 R4. This is open point O1, and it blocks acceptance.
3. **Should `None`, `NONE`, and other capitalizations be covered too?** ADR-0008 R1 covers only `none`. No rule here says what happens to the other spellings, and accepting one as unsigned would be a security hole.

**If `TOKEN_ALG_NONE` wins**, I propose a separate record, ADR-0009, "Report `TOKEN_ALG_NONE` ahead of other token refusals". It would replace ADR-0007 R4 and ADR-0007 R5 with the same requirements, each ending: "except where ADR-0008 R1 applies; this exception holds only while ADR-0008 R1 binds the change." ADR-0008 and ADR-0009 would need to be accepted together. I haven't written it.

**Also noticed**

- ADR-0007 has no rule that requires signature verification, although its title and Decision call for it. ADR-0008 R1 covers only unsigned tokens declared as `none`, not forged or invalid signatures. That gap probably needs its own rule in a new record.
- The ADR-0006 link in ADR-0007 is broken: it points to `0006-key-sources.md`, but the file is `0006-trusted-key-sources.md`.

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

I fixed the ADR-0006 link in ADR-0007: it now points to `0006-trusted-key-sources.md`. Nothing else changed. This is an editorial fix, so it's allowed on an accepted record.
