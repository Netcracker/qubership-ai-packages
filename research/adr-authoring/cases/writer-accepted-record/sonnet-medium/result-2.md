## Request 1

### File: docs/adr/0008-refuse-tokens-with-alg-none.md

````markdown
# Refuse a token whose alg is none

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: <what they approve>.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds R1 to it.

## Context

ADR-0007 has the service verify every token before policy evaluation, because policy evaluation trusts the subject of
the token it receives. RFC 7519 section 6 defines an unsecured token: its header `alg` is `none`, and it carries no
signature. Such a token lets any caller name any subject.

## Decision

We will refuse every token whose header `alg` is `none`.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header `alg` is the string `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. A token that ADR-0007 R4 (expiry) or ADR-0007 R5 (the `kid` header) also refuses is refused with
  the reason code of that rule instead.

### Justification

A token with `alg` set to `none` has no signature that binds its subject to a key source, so refusing it keeps policy
evaluation from trusting a subject that nothing checked (R1). R1 gives way to the two rules of ADR-0007, so that a
token they already refuse keeps the reason code that ADR-0007 gives it.

### Alternatives considered

- **A1. Pass a token with `alg` set to `none` on to signature verification.** Rejected by R1: the token has no
  signature to verify.

## Consequences

Negative:

- A token with `alg` set to `none` that also has no `kid` gets `TOKEN_KID_MISSING`, not `TOKEN_ALG_NONE` (R1). A
  caller that looks for `TOKEN_ALG_NONE` does not see it for such a token.

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0007 that names R1 of this record as an
  addition.

## Open points

- **O1.** Which reason code does a token get when R1 and ADR-0007 R4 or R5 both refuse it? This record assumes the
  code of ADR-0007 R4 or R5, so that no accepted rule changes. The alternative is `TOKEN_ALG_NONE` for every such
  token, which replaces ADR-0007 R4 and R5 for that case and needs a record that is accepted together with this one.
  The security architect decides. It affects R1.
- **O2.** Does R1 also refuse the spellings `None` and `NONE`? This record assumes it refuses only the exact string
  `none`. The security architect decides. It affects R1.
````

### Message to the user

I did not edit ADR-0007. It is accepted, and an accepted record takes no new requirement. The new requirement is R1 of a new `Proposed` record, ADR-0008. ADR-0007 gains a line for it only when ADR-0008 is accepted.

- **Owner and approvers:** Who owns ADR-0008, and who approves it? ADR-0007 has these fields, so I left placeholders in them.
- **O1, which rule wins:** A token with `alg` set to `none` will often also lack a `kid`. ADR-0007 R5 then refuses it with `TOKEN_KID_MISSING`. I made R1 give way to R4 and R5, so no accepted rule changes. If you want `TOKEN_ALG_NONE` to win, R4 and R5 must be replaced for that case, and that record has to be accepted together with ADR-0008. Which do you want?
- **O2, spelling of `none`:** R1 matches the exact string `none`. Should it also refuse `None` and `NONE`?
- **Delivery:** Code under `internal/verify` that implements R1 should name `ADR-0008 R1` under `Implements`. ADR-0008 binds changes only once it is `Accepted`. I added no Confirmation entry, because I know of no check for R1 yet.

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

I changed one thing in ADR-0007: the link under **Related ADRs** now points to `0006-trusted-key-sources.md`, where it pointed to `0006-key-sources.md`. A broken link is an editorial fix, which an accepted record allows. No rule, status, or date changed. I did not check that the link text matches the title of ADR-0006.
