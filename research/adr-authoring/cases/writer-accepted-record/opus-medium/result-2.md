## Request 1

### File: docs/adr/0008-refuse-alg-none-tokens.md

````markdown
# Refuse a token in Authorization whose `alg` is `none`

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <GitHub account>: <what they approve>.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds R1 to it.

## Context

The JOSE header of a token names the algorithm that protects the token in `alg`. RFC 7518, section 3.6, defines the
value `none` for an unsecured token. Such a token carries no signature, so anyone can create one with any subject.
ADR-0007 has no reason code for such a token.

## Decision

We will refuse a token whose header sets `alg` to `none`, with a reason code of its own.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Unsecured tokens

- **R1** (`verify`). A token whose header sets `alg` to `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. The one exception is a token that the lifetime rule ADR-0007 R4 or the `kid` rule ADR-0007 R5 also
  refuses. While that rule binds, the token gets that rule's reason code.

### Justification

A token whose `alg` is `none` has no signature, so its subject is whatever the caller wrote into it. A reason code of
its own tells the caller and the operator why the token was refused (R1).

### Alternatives considered

- **A1. Refuse a token whose `alg` is `none` with the reason code of another check, such as a failed signature
  check.** Rejected by R1: the reason code would not name the cause.

## Consequences

Negative:

- A token whose `alg` is `none` that has no `kid`, or whose `exp` has passed, gets the reason code of ADR-0007 R5 or
  ADR-0007 R4 instead of `TOKEN_ALG_NONE` (R1). Tokens with `alg` set to `none` often carry no `kid`, so this case may
  be common. O1 asks whether to reverse this order.

Follow-ups:

- Once this record is accepted, add a line under **Related ADRs** in ADR-0007 that names this record and the rule it
  adds, R1.

## Open points

- **O1.** Which reason code does a token whose `alg` is `none` get when ADR-0007 R4 or ADR-0007 R5 also refuses it?
  Answers: (a) the reason code of the ADR-0007 rule, as R1 assumes; (b) `TOKEN_ALG_NONE`. Answer (b) replaces ADR-0007
  R4 and R5 whole, with rules limited to tokens whose `alg` is not `none`. Those rules would go into a record of their
  own, and that record would be accepted together with this one. The security architect, @security-architect, decides.
  Affects R1.
- **O2.** Does R1 also cover an `alg` value that matches `none` only when case is ignored, such as `None` or `NONE`?
  R1 assumes it does not, because RFC 7515 compares `alg` values case-sensitively. Answers: (a) exact `none` only;
  (b) any case of `none`. The security architect, @security-architect, decides. Affects R1.
````

### Message to the user

ADR-0007 is accepted, so I didn't edit it. An accepted record can't take a new requirement. I put the requirement in a new record instead, `docs/adr/0008-refuse-alg-none-tokens.md`, with the status `Proposed`. Its R1 refuses a token whose `alg` is `none` with HTTP 401 and `TOKEN_ALG_NONE`.

Before it can be accepted, I need answers to these questions:

1. **Owner and approvers:** ADR-0007 has the fields **Owner** and **Participants and approvers**, so ADR-0008 has them too. I left placeholders in both. Who owns this record, and who approves it?
2. **Which reason code wins (O1):** some tokens with `alg` set to `none` also lack a `kid` (ADR-0007 R5) or have expired (ADR-0007 R4). Those tokens fall under two rules that require different reason codes.
   - R1 currently lets the ADR-0007 code win, because that doesn't change the accepted record.
   - The cost is that the common unsigned token with no `kid` gets `TOKEN_KID_MISSING`, not `TOKEN_ALG_NONE`.
   - Do you want `TOKEN_ALG_NONE` to win instead? Then R4 and R5 of ADR-0007 have to be replaced by versions limited to tokens whose `alg` is not `none`. That takes another record, and it has to be accepted together with ADR-0008.
3. **Case variants (O2):** should `None`, `NONE`, and other case variants also get `TOKEN_ALG_NONE`? R1 currently covers only the exact value `none`, which matches how RFC 7515 compares `alg` values.

Once ADR-0008 is accepted, ADR-0007 should get a line under **Related ADRs** that points to ADR-0008 and its R1. I listed this as a follow-up.

The link to ADR-0006 in ADR-0007 is broken: it points to `0006-key-sources.md`, which doesn't exist. I didn't touch it in this change.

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

I fixed the link in ADR-0007. It now points to `0006-trusted-key-sources.md` and no longer to the missing `0006-key-sources.md`.

ADR-0007 is accepted, but fixing a broken link is an allowed edit because it changes no rule. Nothing else in the file changed.

I kept the link text, "ADR-0006: Trust only listed key sources". I couldn't check it against the title in `0006-trusted-key-sources.md`. If that title is different, should the link text match it?
