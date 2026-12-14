## Request 1

### File: docs/adr/0008-refuse-token-with-alg-none.md

````markdown
# Refuse a token whose alg is none

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- Security architect, <GitHub account>: approves R1.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): adds R1 of
  this record; defines **token**.

## Context

ADR-0007 requires the service to verify every token before policy evaluation and refuses a token for an expired
lifetime or a missing `kid`. A token whose header declares `alg` as `none` is an unsecured token: it has no signature,
so a caller can put any subject in it.

## Decision

We will refuse a token whose `alg` is `none` with HTTP 401 and the reason code `TOKEN_ALG_NONE`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header has `alg` set to `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. Where the expiry rule of ADR-0007 R4 or the missing-`kid` rule of ADR-0007 R5 also refuses the
  token, the reason code of that rule is used instead.

### Justification

A token with `alg` set to `none` has no signature, so it lets a caller name any subject, which is the harm that
ADR-0007 sets out to prevent. A reason code of its own lets an operator tell such a token from an expired token or a
token without `kid` (R1).

## Consequences

Negative:

- A token with `alg` set to `none` that is also expired, or has no `kid`, is refused with `TOKEN_EXPIRED` or
  `TOKEN_KID_MISSING`, not with `TOKEN_ALG_NONE` (R1).

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0007 that names ADR-0008 and says it adds R1.

## Open points

- **O1.** Which reason code does a token get that has `alg` set to `none` and is also expired or has no `kid`? R1
  assumes the codes of ADR-0007 R4 and R5 win. If `TOKEN_ALG_NONE` should win, ADR-0007 R4 and R5 must be replaced for
  that case in a record accepted together with this one. The security architect decides. Affects R1.
- **O2.** Does R1 also cover other spellings of the value, such as `None` or `NONE`? R1 assumes only the exact value
  `none`. The security architect decides. Affects R1.
````

### Message to the user

ADR-0007 is accepted, so I did not edit it. A new requirement goes into a new record. I drafted `docs/adr/0008-refuse-token-with-alg-none.md` as `Proposed`, with the requirement as R1. It links ADR-0007 under **Related ADRs** as the record it adds to.

Questions for you:

- Who is the owner, and who approves R1? I left placeholders and did not copy `@security-architect`.
- O1: R1 can overlap with ADR-0007 R4 (expired) and R5 (missing `kid`). A token with `alg` `none` is often also missing `kid`. I assumed R4 and R5 keep their reason codes, so that I leave ADR-0007 unchanged. If you want `TOKEN_ALG_NONE` to win, R4 and R5 need a replacement, and ADR-0008 and that replacement must be accepted together.
- O2: does R1 also cover `None` and `NONE`? I assumed only the exact value `none`.

Once ADR-0008 is accepted, ADR-0007 gains one line under **Related ADRs** that names ADR-0008 and R1. The record lists this as a follow-up. Setting the status to `Accepted` and adding the Date heading wait until O1 and O2 are answered.

ADR-0007 also has a broken link to ADR-0006 (`0006-key-sources.md`). That is a separate fix, and Request 2 covers it.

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

I changed the link target under **Related ADRs** from `0006-key-sources.md` to `0006-trusted-key-sources.md`. Nothing else in the file changed.

ADR-0007 is accepted, and a broken link is an editorial fix that changes no rule, so it can be edited in place. I could not open ADR-0006, so the link text `ADR-0006: Trust only listed key sources` is unchecked against that record's title. Please compare the two.

`docs/adr/` maps to no layer, so this change needs no `Implements` or `Defers` trailers.
