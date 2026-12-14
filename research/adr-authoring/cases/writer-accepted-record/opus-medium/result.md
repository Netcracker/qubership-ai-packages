## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse every token in Authorization whose `alg` is `none`

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: <what they approve>.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds R1 to it.

## Context

A JSON Web Token whose JOSE header sets `alg` to `none` has no signature (RFC 7518, section 3.6). Some JWT libraries
take the algorithm from the token header. Such a library accepts a token like this without a key, so the subject of the
token reaches policy evaluation unchecked. None of the service's reason codes names this cause.

## Decision

We will refuse every token whose JOSE header sets `alg` to `none`, with a reason code of its own.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Unsigned tokens

- **R1** (`verify`). A token whose JOSE header sets `alg` to `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. The expiry rule of ADR-0007 R4 or the missing-`kid` rule of ADR-0007 R5 may also refuse the token.
  In that case, and only while that rule binds the change, the token gets the reason code of that rule.

### Justification

A token with `alg` set to `none` names a subject that no key source has signed, so the service refuses it before policy
evaluation (R1). With a reason code of its own, a log query can find the callers that send such tokens (R1). The rules
of ADR-0007 win where they also refuse the token, so ADR-0007 stays as it is (R1).

### Alternatives considered

- **A1. Let signature verification refuse a token with `alg` set to `none` under whatever reason it gives.** Rejected
  by R1: the refusal would carry no reason code that names the cause.

## Consequences

Negative:

- A token with `alg` set to `none` that is also expired, or that has no `kid`, gets `TOKEN_EXPIRED` or
  `TOKEN_KID_MISSING` instead of `TOKEN_ALG_NONE` (R1).

Follow-ups:

- Once this record is accepted, add a line under **Related ADRs** in ADR-0007 that names this record and says it adds
  R1.

## Open points

- **O1.** Which reason code a token gets when `alg` is `none` and it is also expired or has no `kid`. R1 assumes the
  codes of ADR-0007 R4 and R5 win, so that ADR-0007 stays as it is. Under that assumption, a token with `alg` set to
  `none` and no `kid` gets `TOKEN_KID_MISSING`. Most such tokens have no `kid`, so `TOKEN_ALG_NONE` would appear only
  rarely. The other answer is that `TOKEN_ALG_NONE` wins. That answer replaces ADR-0007 R4 and R5 whole, and the
  replacements need a record of their own that is accepted together with this one. The security architect decides.
  Affects R1.
- **O2.** Whether `alg` counts as `none` only in that exact form, or in any letter case, such as `None`. R1 assumes the
  exact form, because RFC 7515, section 4.1.1, makes `alg` values case-sensitive. The security architect decides.
  Affects R1.
````

### Message to the user

I didn't change ADR-0007, because it's accepted and an accepted record doesn't take new requirements. I put the
requirement in a new record, `docs/adr/0008-refuse-tokens-with-alg-none.md`, as R1 with the status `Proposed`. It lists
ADR-0007 under **Related ADRs** as the record it adds to. Once ADR-0008 is accepted, ADR-0007 gets a matching line under
its own **Related ADRs**, which is recorded as a follow-up.

Please answer these questions:

1. **Owner and approvers:** who owns ADR-0008, and who approves it? The record has placeholders for both. Is it
   @security-architect, as for ADR-0007?
2. **Which reason code wins (O1):** an `alg: none` token that is also expired or has no `kid` matches both the new rule
   and the expiry rule (ADR-0007 R4) or the missing-`kid` rule (ADR-0007 R5), which return different reason codes.
   - I wrote R1 so that ADR-0007's codes win, which leaves ADR-0007 unchanged.
   - The catch is that most `alg: none` tokens have no `kid`, so they would get `TOKEN_KID_MISSING`, not
     `TOKEN_ALG_NONE`.
   - If `TOKEN_ALG_NONE` should win, ADR-0007 R4 and R5 have to be replaced in full. That takes another record, accepted
     together with ADR-0008.

   Which do you want?
3. **Letter case (O2):** should only the exact value `none` count, or any letter case, such as `None`?

O1 and O2 block acceptance.

I couldn't read ADR-0006, so I haven't checked it for rules that also decide what happens to such a token. Also,
ADR-0007's link to ADR-0006 points to `0006-key-sources.md`, which doesn't exist. That's a separate editorial fix.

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

I fixed the link to ADR-0006 under **Related ADRs** in ADR-0007. It pointed to `0006-key-sources.md` and now points to
`0006-trusted-key-sources.md`. Nothing else in the record changed. An accepted record can take this edit because it's
an editorial fix that changes no rule.

I kept the link text, "ADR-0006: Trust only listed key sources", because I couldn't read ADR-0006. Does that match the
title of `docs/adr/0006-trusted-key-sources.md`? If not, I'll change the link text to the actual title.
