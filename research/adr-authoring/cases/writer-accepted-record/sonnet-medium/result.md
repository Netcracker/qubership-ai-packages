## Request 1

### File: docs/adr/0008-refuse-token-with-alg-none.md

````markdown
# Refuse a token whose alg is none

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rule.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds R1 to its verification rules.

## Context

ADR-0007 has the service verify every token before the request reaches policy evaluation. The header of a token names
its signing algorithm in `alg`. The value `none` declares an unsecured token, which carries no signature to verify.

## Decision

We will refuse every token whose `alg` is `none`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header `alg` is `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`.

### Justification

A token with `alg` set to `none` has no signature, so nothing binds its subject to a key. Refusing it by name (R1) stops
a caller from naming any subject by choosing that algorithm.

### Alternatives considered

- **A1. Verify the signature with the algorithm that the token header names.** Rejected by R1: a token that names
  `none` would then pass as verified without any key.

## Consequences

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0007 that names ADR-0008 R1 as an addition.

## Open points

- **O1.** Does a case variant of the value, such as `None` or `NONE`, count as `none` in R1? The answers are "only the
  exact value `none`" and "any letter case". The security architect decides. This affects R1.
- **O2.** Which reason code does a token get when R1 and a rule of ADR-0007 both apply, such as an expired token whose
  `alg` is `none`? The answers are "`TOKEN_ALG_NONE` wins" and "the first failing check in a fixed order wins". The
  security architect decides. This affects R1, ADR-0007 R4, and ADR-0007 R5.
````

### Message to the user

ADR-0007 is `Accepted`, so it takes no new requirement. I put the requirement into a new `Proposed` record, ADR-0008 R1, and left ADR-0007 unchanged. When ADR-0008 is accepted, ADR-0007 gains a line under **Related ADRs** that names the addition. That line is listed as a follow-up in the record.

Questions:

1. Who is the owner of ADR-0008, and who approves it? ADR-0007 has both fields, so the new record has them too. They hold placeholders until you answer.
2. Is O1 right to treat `None` and `NONE` as an open question? I wrote the rule with the exact value you gave, `none`.
3. O2 asks which reason code wins when a token breaks several rules. ADR-0007 R4 and R5 already overlap in the same way. The status stays `Proposed` until both open points are answered.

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

I changed one thing: the link target under **Related ADRs** is now `0006-trusted-key-sources.md`, where it was `0006-key-sources.md`. This is an editorial fix that changes no rule, so the accepted record can take it.

I had no checkout, so I couldn't confirm that the link text, "ADR-0006: Trust only listed key sources", matches the title of ADR-0006. Please check it.
