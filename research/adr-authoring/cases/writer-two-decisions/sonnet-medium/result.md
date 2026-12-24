## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation.

## Decision

We will verify the signature of every token before policy evaluation, and refuse a token whose signature does not verify.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every token before policy evaluation. It refuses a
  token whose signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I drafted ADR-0006 for the signature decision only.

**The health endpoint needs its own record.** The platform team decided it, not the security architect, and it would change for different reasons. I suggest ADR-0007, "Answer `GET /healthz` with HTTP 200 while the process runs", in the `server` layer. Should I write it?

**Status.** ADR-0006 is `Proposed`. Has the team signed off? If so, I can set it to `Accepted` and add the acceptance date.

**Gaps in the notes:**

- Which signing algorithms and keys count for a signature to verify? ADR-0006 R1 does not limit either one. I recommend recording an algorithm allowlist and the trusted key sources.
- What should the service answer to a request that carries no token? ADR-0006 R1 does not cover that case.
- Why was this chosen, and were other options weighed? The notes give neither, so the record has no justification or alternatives.

**Not checked.** I had no checkout, so I could not compare the new rule with the rules in records 0001 to 0005. I also used the skill's template without comparing its metadata with theirs. The layer tags on ADR-0006 R1 assume that `server` produces the HTTP response and controls what runs before policy evaluation.

## Request 2

### File: docs/adr/0006-take-signing-keys-from-jwks-and-require-kid.md

````markdown
# Verify tokens with cached JWKS keys from trusted sources, and require `kid`

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation.
[RFC 7515, section 4.1.4](https://www.rfc-editor.org/rfc/rfc7515#section-4.1.4), makes the `kid` header parameter
optional.

## Decision

We will verify tokens with signing keys from the JWKS of trusted key sources, hold each loaded key set for 5 minutes,
and require `kid` in the token header.

### Terms

- **trusted key source**: a source of signing keys that is listed in `<trusted key source list>` (O1).
- **key set**: the keys in the JWKS of one trusted key source.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys from the JWKS of each trusted key source, and from no other source.
- **R2** (`keys`). The service holds each loaded key set for 5 minutes.

#### Token header

- **R3** (`verify`, `server`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A token without `kid` is refused even though RFC 7515 allows it (R3), so an issuer that omits `kid` cannot be used.
- A key that a key source withdraws can stay in use while the service holds the key set that contains it (R2).

## Open points

- **O1.** Which key sources are trusted, and where are they listed? The answers under consideration are a file in the
  repository and the configuration of each installation. The security architect decides. Affects R1.
- **O2.** Is 5 minutes also the longest time a key set can be used when a reload fails? Either the service stops using
  the key set after 5 minutes, or it keeps using the key set until a reload succeeds. The security architect decides.
  Affects R2.
- **O3.** Can the service reload a key set before 5 minutes have passed, for example when a token has an unknown `kid`?
  The answers are yes and no. The security architect decides. Affects R2.
````

### Message to the user

I drafted ADR-0006 as one record, because one authority decided all three choices and they change together.

It stays `Proposed` until these questions for the security architect are answered:

- **ADR-0006 O1:** Which key sources are trusted, and where are they listed?
- **ADR-0006 O2:** If a reload fails after 5 minutes, should the service keep using the old key set or stop using it?
- **ADR-0006 O3:** Can the service reload early, for example when it sees an unknown `kid`? Without early reload, tokens signed with a newly published key can fail until the next reload.

**Please confirm:**

- I read "trusted" to mean that the service takes keys from no other source, and wrote that into ADR-0006 R1.
- The notes give no reasons or rejected options, so the record has no justification or alternatives. Were any weighed?

**Not covered by the notes:** the record does not say what happens to a token whose `kid` matches no key, or whose signature does not verify. If no existing record settles these, they need a decision.

**Not checked.** I had no checkout, so I could not compare the new rules with the rules in records 0001 to 0005. I also used the skill's template without comparing its metadata with theirs. The `server` tag on ADR-0006 R3 assumes that `server` produces the HTTP response.
