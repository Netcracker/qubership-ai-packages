## Request 1

### File: docs/adr/0008-refuse-alg-none-tokens.md

````markdown
# Refuse a token in Authorization whose `alg` is `none`

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- Security architect, @security-architect: approves the rules.

### Related ADRs

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): this record
  adds R1 to it.

## Context

ADR-0007 decides that the service verifies every token before the request reaches policy evaluation. Its rules give
each refusal they require a reason code, so a caller and an operator can tell the refusals apart.

A token whose header sets `alg` to `none` is an Unsecured JWS and carries no signature (RFC 7518, section 3.6). No rule
of ADR-0007 states the result for such a token.

## Decision

We will refuse every token whose header sets `alg` to `none`, with a reason code of its own, before the request reaches
policy evaluation.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Algorithm

- **R1** (`verify`). A token whose header sets `alg` to `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. This rule does not apply to a token that the expiry rule ADR-0007 R4 or the `kid` rule ADR-0007 R5
  refuses, and this exception holds only while that rule binds the change.

### Justification

A token with no signature binds its subject to no key source, so the service must not pass it to policy evaluation. A
reason code of its own lets a caller and an operator tell this refusal apart from the expiry and `kid` refusals (R1).
R1 gives way to the expiry and `kid` rules of ADR-0007, so that those accepted rules keep their reason codes and need
no replacement (R1).

### Alternatives considered

- **A1. Leave a token whose `alg` is `none` to the signature check, with whatever reason code that check returns.**
  Rejected by R1: the refusal would carry no reason code that names the cause.

## Consequences

Negative:

- A token whose `alg` is `none` and that is also expired, or has no `kid`, gets the reason code of ADR-0007 R4 or R5,
  not `TOKEN_ALG_NONE` (R1). In return, ADR-0007 stays as it is.

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** in ADR-0007 that names this record and the rule R1
  it adds.

## Open points

- **O1.** Which reason code does a token get when its `alg` is `none` and it is also expired or has no `kid`? R1 assumes
  that the expiry and `kid` rules of ADR-0007 win. The other answer is that R1 wins. That answer requires replacing
  ADR-0007 R4 and R5 whole with rules that leave out a token whose `alg` is `none`, in a record whose title covers them.
  The security architect decides. Affects R1.
- **O2.** Does R1 match only the exact value `none`, or any capitalization of it, such as `None` or `NONE`? RFC 7515
  compares `alg` values case-sensitively, so R1 as written matches only `none`. The security architect decides.
  Affects R1.
````

### Message to the user

ADR-0007 is accepted, so I left it unchanged and put the new requirement in ADR-0008, `docs/adr/0008-refuse-alg-none-tokens.md`, as `Proposed`. ADR-0008 R1 refuses a token whose `alg` is `none` with HTTP 401 and `TOKEN_ALG_NONE`. ADR-0008 lists ADR-0007 under **Related ADRs** and says which rule it adds. When ADR-0008 is accepted, ADR-0007 should get a matching line pointing back to it. That step is listed under **Follow-ups**.

Two open points keep the record at `Proposed`:

- **O1:** A token can have `alg` set to `none` and also be expired or have no `kid`. ADR-0007 R4 and R5 already give such a token a different reason code. I assumed ADR-0007's rules win, so ADR-0007 doesn't have to change. Should `TOKEN_ALG_NONE` win instead? That would mean replacing ADR-0007 R4 and R5 with a new accepted record.
- **O2:** Should R1 also match other capitalizations, such as `None` or `NONE`, or only the exact value `none`?

Questions:

- Who owns ADR-0008? I left `<owner>` in the **Owner** field. Is it @security-architect, like ADR-0007?
- ADR-0007 doesn't say which of R4 and R5 wins when a token is both expired and has no `kid`. Do you want a record that settles this?

Separately, ADR-0007 links to `0006-key-sources.md`, which doesn't exist. I can fix that link as an editorial change.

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

I fixed the link to ADR-0006 in ADR-0007. It now points to `0006-trusted-key-sources.md` instead of `0006-key-sources.md`. This is an editorial fix that changes no rule, so it can go into the accepted record directly. The rest of ADR-0007 is unchanged. I kept the link text "ADR-0006: Trust only listed key sources". If ADR-0006's title is different, tell me and I'll update the text to match.
