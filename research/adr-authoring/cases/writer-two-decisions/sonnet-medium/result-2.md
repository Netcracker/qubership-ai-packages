## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. This record settles what the service does about the token's signature.

## Decision

We will verify the signature of every token before policy evaluation, and refuse a token whose signature does not verify.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of every token before policy evaluation, and refuses a token whose signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I wrote ADR-0006 for the security architect's decision only.

**The health check needs its own record.** The platform team decided it, it changes for a different reason, and a reader would not look for it under a title about token signatures. I suggest ADR-0007, "Answer `GET /healthz` with HTTP 200 while the process runs", in the `server` layer. Should I write it?

**Before you accept ADR-0006:**

- **Sign-off:** it is `Proposed`. Has the decision been signed off? If so, I can set it to `Accepted` with the acceptance date.
- **Earlier records:** I have not seen the contents of ADR-0001 to ADR-0005. Please check them for rules on signature verification or refusal responses, which ADR-0006 might need to cite or replace.
- **Meaning of "verifies":** the notes do not say which algorithms or keys count. Does an earlier record settle this? If not, the security architect needs to decide it, because ADR-0006 R1 does not limit either one.
- **Layer:** I tagged ADR-0006 R1 `verify` without seeing the code. If `internal/server` writes the 401 response, the rule should carry the `server` tag too.

## Request 2

### File: docs/adr/0006-verify-tokens-with-jwks-keys-and-require-kid.md

````markdown
# Verify tokens with keys from trusted JWKS, held for 5 minutes, and require `kid`

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. Token verification needs signing keys, and this record settles where the service gets them, how long it holds them, and what it requires of a token header to use them.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold a loaded key set for 5 minutes, and refuse a token whose header has no `kid`.

### Terms

- **trusted key source**: a source of signing keys that the service's configuration lists as trusted.
- **key set**: the signing keys loaded from the JWKS of one trusted key source.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys from the JWKS of each trusted key source, and from nowhere else.
- **R2** (`keys`). The service holds a loaded key set for 5 minutes from the time of loading, and does not use that key set after the 5 minutes end.

#### Token header

- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A key that a trusted key source removes from its JWKS can still be used for up to 5 minutes (R2).
- A token without `kid` is refused even if a key from a trusted key source would verify its signature (R3).

## Open points

- **O1.** Which key sources are trusted, and are their JWKS the only allowed origin of signing keys? R1 assumes that the service's configuration lists the trusted key sources and that no other origin is allowed. The alternatives are a list fixed by a decision record, or additional origins such as a static key in the configuration. The security architect decides. Affects R1.
- **O2.** What happens if a key set cannot be loaded again after 5 minutes? R2 assumes that the old key set is no longer used. The alternative is to keep using it until a load succeeds, which keeps tokens verifiable during an outage of the key source but also keeps removed keys in use longer. The security architect decides. Affects R2.
- **O3.** May the service load a key set again before the 5 minutes end, for example when a token has a `kid` that the key set does not contain? The answers are yes, which picks up new keys sooner, or no, which limits how often tokens can cause a load. The security architect decides. Affects R2.
````

### Message to the user

I wrote one record, ADR-0006, because the security architect decided all three choices and they change together. It stays `Proposed` until these questions are answered, and the security architect decides each one:

1. **Trusted key sources (ADR-0006 O1):** which sources are trusted, and where are they listed? I assumed the service's configuration lists them and that signing keys come from nowhere else.
2. **Failed reload (ADR-0006 O2):** may the service keep using a key set older than 5 minutes if it cannot load a new one? I assumed it may not.
3. **Early reload (ADR-0006 O3):** may an unknown `kid` trigger a load before the 5 minutes end? If not, tokens signed with a newly added key can fail for up to 5 minutes.

The notes also do not say how the service answers a token whose `kid` matches no key, or one whose signature does not verify. If no earlier record covers these cases, they need a decision.

I have not seen the contents of ADR-0001 to ADR-0005. Please check them for rules on signing keys, caching, or refusal responses, which ADR-0006 might need to cite or replace. I also assigned the `keys` and `verify` layer tags without seeing the code.
