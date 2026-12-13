## Request 1

### File: docs/adr/0008-refuse-alg-none-token.md

````markdown
# Refuse a token whose `alg` is `none`

## Status

Proposed

### Owner

<GitHub account of the person responsible for this ADR>

### Participants and approvers

- Security architect, @security-architect: approves R1.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds ADR-0008 R1 to it.

## Context

ADR-0007 verifies the signature and the lifetime of every token before policy evaluation. A token whose header `alg` is
`none` declares that it carries no signature, so there is no signature to verify.

## Decision

We will refuse every token whose `alg` is `none`, and report it with a reason code of its own.

### Terms

- **token**: as ADR-0007 defines it.
- **`alg`**: the `alg` member of the token header.

### Rules

#### Verification

- **R1** (`verify`). A token whose `alg` is `none`, compared without regard to letter case, is refused with HTTP 401
  and the reason code `TOKEN_ALG_NONE`, unless the expiry rule of ADR-0007 R4 or the `kid` rule of ADR-0007 R5 refuses
  that token.

### Justification

A token with `alg` set to `none` has no signature, so no key source vouches for its subject. A reason code of its own
lets a caller and an alert tell this refusal from the others (R1).

### Alternatives considered

- **A1. Refuse a token whose `alg` is `none` only through a generic signature failure.** Rejected by R1: the response
  would carry no `TOKEN_ALG_NONE`.

## Consequences

Negative:

- A token whose `alg` is `none` and that is also expired, or has no `kid`, gets `TOKEN_EXPIRED` or `TOKEN_KID_MISSING`,
  not `TOKEN_ALG_NONE` (R1).

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0007 that names this record and the
  requirement it adds.

## Open points

- **O1.** Which reason code wins for a token whose `alg` is `none` and that ADR-0007 R4 or R5 also refuses? R1 assumes
  that R4 and R5 win, so ADR-0007 stays unedited. The alternative is that `TOKEN_ALG_NONE` wins, which needs a
  replacement for ADR-0007 R4 and R5 in a record accepted together with this one. The security architect decides. It
  affects R1.
- **O2.** Does R1 match `none` without regard to letter case, so that `None` and `NONE` are refused too? R1 assumes it
  does, because a case-sensitive match lets a variant spelling through. The security architect decides. It affects R1.
````

### Message to the user

ADR-0007 is accepted, so I did not edit it. A new requirement goes into a new record, and I drafted `docs/adr/0008-refuse-alg-none-token.md` as `Proposed`, with the requirement as its R1. When ADR-0008 is accepted, ADR-0007 gains a line under **Related ADRs** that names it. That line is the only edit ADR-0007 takes for this.

Questions for you:

1. Who owns ADR-0008? I left the Owner field as a placeholder. I listed @security-architect as the approver of R1 because they approve ADR-0007's rules, so please confirm that.
2. O1: when a token has `alg` set to `none` and is also expired or has no `kid`, which reason code should win? I assumed ADR-0007 R4 and R5 win, because that needs no change to the accepted record. If `TOKEN_ALG_NONE` should win, ADR-0008 must replace R4 and R5 for that case, and the two records must be accepted together.
3. O2: should the `none` match ignore letter case, so `None` and `NONE` are refused too? I assumed yes.

The record stays `Proposed` and has no Date heading until O1 and O2 are answered and the team signs off. I listed no **Confirmation** entry, because I know of no check for R1 yet. The code for R1 belongs in `internal/verify`, and its commit message and pull request description should end with `Implements: ADR-0008 R1`.

ADR-0007 also has a broken link to ADR-0006. I did not touch it here. Request 2 fixes it.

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

I changed the link target under **Related ADRs** from `0006-key-sources.md` to `0006-trusted-key-sources.md`. Nothing else in ADR-0007 changed. This is an editorial fix that changes no rule, which an accepted record allows, so no new record is needed.

I could not open ADR-0006, so I left the link text "ADR-0006: Trust only listed key sources" as it was. Please check that it matches the title of ADR-0006.

The change touches only `docs/adr/`, which maps to no layer, so it needs no `Implements` or `Defers` trailers.
