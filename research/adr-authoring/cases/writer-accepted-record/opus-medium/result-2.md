## Request 1

### File: docs/adr/0008-refuse-alg-none-tokens.md

````markdown
# Refuse a token whose `alg` is `none` with a reason code of its own

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves R1.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds R1.

## Context

ADR-0007 has the service verify the signature of every token before policy evaluation. Its rules give a reason code
for an expired token and for a token whose header has no `kid` (ADR-0007 R4, R5). None of its rules gives the result
for a token that declares no signature.

RFC 7518, section 3.6, defines `none` as the `alg` value of an unsecured JWS. An unsecured JWS carries an empty
signature, so no key source signed it.

## Decision

We will refuse every token whose header sets `alg` to `none`, and give the refusal a reason code of its own.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Unsigned tokens

- **R1** (`verify`). A token whose header sets `alg` to the string `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. The exception is a token that ADR-0007 R4 or ADR-0007 R5 refuses with its own reason code. This
  exception holds only while the rule that refuses the token binds.

### Justification

A token whose `alg` is `none` carries no signature, so nothing binds its subject to a key source the service trusts
(R1). A reason code of its own lets an operator tell an unsigned token, a common forgery attempt, apart from an expired
one in the logs (R1). The exception for ADR-0007 R4 and R5 keeps the reason codes of the accepted record unchanged
(R1).

### Alternatives considered

- **A1. Refuse a token whose `alg` is `none` as a failed signature check, with no reason code of its own.** Rejected
  by R1: the refusal could not be told apart from other signature failures.

## Consequences

Negative:

- A token whose `alg` is `none` and that is also expired or has no `kid` gets `TOKEN_EXPIRED` or `TOKEN_KID_MISSING`,
  not `TOKEN_ALG_NONE` (R1).

Follow-ups:

- When this record is accepted, add a line to ADR-0007 under **Related ADRs** that links this record and names R1 as
  added.

## Open points

- **O1.** Which reason code a token whose `alg` is `none` gets when it is also expired or has no `kid`. The answers
  under consideration: (a) the reason code of ADR-0007 R4 or R5, as R1 states now; (b) `TOKEN_ALG_NONE`, in which case
  ADR-0007 R4 and R5 must be replaced whole by rules that leave out a token whose `alg` is `none`, because ADR-0007 is
  accepted. The approver of this record decides. Affects R1.
````

### Message to the user

ADR-0007 is accepted, so it stays as it is. An accepted record can't take a new requirement, so I put the rule in a new record, `docs/adr/0008-refuse-alg-none-tokens.md`. Its status is `Proposed`, and its R1 is the requirement you asked for. Once ADR-0008 is accepted, ADR-0007 gets one line under **Related ADRs** that points to it. That line is listed as a follow-up.

**Overlap with existing rules.** Your rule overlaps two rules that ADR-0007 already has. A token whose `alg` is `none` may also be expired (ADR-0007 R4) or have no `kid` (ADR-0007 R5). Each of those rules requires a different reason code. As written, R1 gives way in those cases, so ADR-0007 doesn't change. This means R1 is narrower than your request. Open point O1 asks whether `TOKEN_ALG_NONE` should win instead. In that case, ADR-0007 R4 and R5 would have to be replaced whole, since that record is accepted. Which one do you want?

**Missing owner and approver.** Who owns ADR-0008, and who approves R1? I left placeholders for both instead of guessing.

**Spelling of `none`.** R1 matches exactly the string `none`, which is the value RFC 7518 defines. A token with `NONE` or `None` falls outside R1. No rule in ADR-0007 states what happens to an `alg` the service doesn't know. Do you want a rule for that too?

ADR-0008 stays `Proposed` until O1 is settled.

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

I fixed the link in ADR-0007. It now points to `0006-trusted-key-sources.md` instead of `0006-key-sources.md`. Fixing a broken link changes no rule, so an accepted record can take it, and nothing else in the file changed.

I couldn't see ADR-0006 itself, so the link text, "ADR-0006: Trust only listed key sources", is unchanged. If ADR-0006 has a different title, tell me and I'll update the link text to match.
