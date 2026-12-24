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

- [ADR-0007: Verify every token in Authorization before policy evaluation](0007-verify-every-token.md): defines
  **token**. ADR-0008 R1 adds the refusal of a token whose `alg` is `none`.

## Context

The `alg` header parameter of a token names the algorithm that secures it. The value `none` marks a token with no
signature ([RFC 7518, section 3.6](https://www.rfc-editor.org/rfc/rfc7518#section-3.6)), so anyone can write such a
token and name any subject in it.

## Decision

We will refuse every token whose `alg` is `none`, with a reason code of its own.

### Terms

- **token**: as ADR-0007 defines it.

### Rules

#### Verification

- **R1** (`verify`). A token whose header has the `alg` value `none` is refused with HTTP 401 and the reason code
  `TOKEN_ALG_NONE`. Where ADR-0007 R4 or ADR-0007 R5 binds the change and also refuses the token, that rule decides the
  reason code instead.

## Consequences

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** in `docs/adr/0007-verify-every-token.md` that links
  this record and says that ADR-0008 R1 adds the refusal of a token whose `alg` is `none`.

## Open points

- **O1.** Which reason code does a token get when its `alg` is `none` and ADR-0007 R4 or ADR-0007 R5 also refuses it?
  R1 assumes the code of the ADR-0007 rule, which leaves the accepted rules unchanged. The other answer is
  `TOKEN_ALG_NONE`, which requires replacing ADR-0007 R4 and ADR-0007 R5. @security-architect, who approves the rules
  of ADR-0007, decides. Affects R1.
````

### Message to the user

I put the requirement in a new record, `docs/adr/0008-refuse-alg-none.md`, as ADR-0008 R1 with the status `Proposed`. ADR-0007 is accepted, so its rules are final and I left the file unchanged. When ADR-0008 is accepted, ADR-0007 gets a line under **Related ADRs** that points to it.

I need two answers before ADR-0008 can be accepted:

1. **Which reason code wins when a token breaks two rules?** A token with `alg` `none` can also be expired (ADR-0007 R4) or have no `kid` (ADR-0007 R5), and each of those rules sets its own code.
   - **ADR-0007's code wins:** I assumed this, because it leaves the accepted rules alone. The catch is that an unsigned token with no `kid` is reported as `TOKEN_KID_MISSING`, not `TOKEN_ALG_NONE`.
   - **`TOKEN_ALG_NONE` always wins:** ADR-0007 R4 and ADR-0007 R5 would then need replacements limited to tokens whose `alg` is not `none`. I would propose a separate record for those, accepted together with ADR-0008.

   The token is refused with HTTP 401 either way. ADR-0008 O1 records this question.
2. **Who owns ADR-0008, and who approves it?** I left placeholders for both. Should it be @security-architect, as in ADR-0007?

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

I fixed the link to ADR-0006 in ADR-0007: it now points to `0006-trusted-key-sources.md` instead of `0006-key-sources.md`. I edited the accepted record in place because this is an editorial fix that changes no rule. Nothing else in the file changed, and its status and date stay the same.
