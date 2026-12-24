## Request 1

### File: docs/adr/0008-refuse-alg-none.md

````markdown
# Refuse a token whose `alg` is `none` with its own reason code

## Status

Proposed

### Owner

@security-architect

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record adds
  ADR-0008 R1 to it. ADR-0007 defines **token**.

## Context

A token whose header has the `alg` value `none` is an unsecured JSON Web Token, which carries no signature
([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)).

## Decision

We will refuse a token whose `alg` is `none` with a reason code of its own, also where the token is expired or has no
`kid`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`, also where the token's `exp` is earlier than the time of the check or its header has no `kid`.

## Consequences

Negative:

- A caller that sends an expired token, or a token with no `kid`, whose `alg` is `none` gets `TOKEN_ALG_NONE` rather than
  `TOKEN_EXPIRED` or `TOKEN_KID_MISSING`.

Follow-ups:

- When this record is accepted, ADR-0007 gains a line under **Related ADRs** that says ADR-0008 adds ADR-0008 R1.

## Open points

- **O1.** Does ADR-0008 R1 also cover other capitalizations, such as `None` and `NONE`? @security-architect decides. The
  answers are "only the exact value `none`", which ADR-0008 R1 assumes, and "any capitalization".
````

### Message to the user

I put the requirement in a new record, ADR-0008, because ADR-0007 is accepted and takes no new rules. ADR-0007 is unchanged. ADR-0008 is `Proposed`, so it binds nothing yet.

**Do not accept ADR-0008 on its own.** ADR-0008 R1 contradicts two accepted rules when a token with `alg` `none` also meets their condition:

- ADR-0007 R4 requires `TOKEN_EXPIRED` for an expired token.
- ADR-0007 R5 requires `TOKEN_KID_MISSING` for a token with no `kid`.

I assumed that `TOKEN_ALG_NONE` wins, since you stated the requirement without exceptions. ADR-0007 R4 and ADR-0007 R5 then need replacements. They are about expiry and `kid`, so I propose a separate record, ADR-0009, accepted together with ADR-0008. Its two rules would be:

- Replacing ADR-0007 R4: "A token whose `exp` is earlier than the time of the check is refused with HTTP 401 and the reason code `TOKEN_EXPIRED`, except where ADR-0008 R1 binds the change and applies to the token."
- Replacing ADR-0007 R5: "A token whose header has no `kid` is refused with HTTP 401 and the reason code `TOKEN_KID_MISSING`, except where ADR-0008 R1 binds the change and applies to the token."

Questions for you:

1. Should I write ADR-0009?
2. ADR-0007 R4 and ADR-0007 R5 also overlap each other: which reason code should an expired token with no `kid` get? ADR-0009 could settle that too.
3. Should `None` and `NONE` get `TOKEN_ALG_NONE` (ADR-0008 O1)?
4. Is @security-architect the right owner and approver for ADR-0008? I copied both from ADR-0007.

The ADR-0006 link in ADR-0007 is also broken: it should point to `0006-trusted-key-sources.md`. I can fix that as an editorial change.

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

I fixed the link in ADR-0007: it now points to `0006-trusted-key-sources.md`. Nothing else in the record changed. An accepted record allows this edit because it changes no rule.

One thing to decide separately: an expired token with no `kid` matches both ADR-0007 R4 and ADR-0007 R5, which require different reason codes. Which one should win? Settling it takes a new record, and I can draft it.
