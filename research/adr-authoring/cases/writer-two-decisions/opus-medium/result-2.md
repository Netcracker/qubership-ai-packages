## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation, which decides on the request.

## Decision

We will verify the signature of every token before policy evaluation, and refuse a token whose signature does not
verify.

### Rules

#### Signature verification

- **R1** (`verify`). The service starts policy evaluation for a request that carries a token only after the signature of
  that token verifies.
- **R2** (`verify`). The service refuses a token that has no signature, or whose signature does not verify, with HTTP
  401 and the reason code `TOKEN_SIGNATURE_INVALID`.

## Open points

- **O1.** Does a token that has no signature get the same response as a token whose signature does not verify? R2
  assumes that it does. The other answer is a separate reason code for a token that has no signature. The security
  architect decides. Affects R2.
````

### Message to the user

I wrote `docs/adr/0006-verify-token-signatures-before-policy-evaluation.md` with the status `Proposed`. It covers only the token signature decision.

**Left out: the health endpoint.** `GET /healthz` is a separate decision. The platform team made it, for a different reason (Kubernetes restarts), and it would change independently of token verification. I propose a second record, "Answer `GET /healthz` with HTTP 200 while the process runs". Do you want me to write it?

Questions:

1. For the security architect: does a token with no signature also get `TOKEN_SIGNATURE_INVALID`? ADR-0006 R2 assumes so. ADR-0006 O1 records the question and blocks acceptance until it is answered.
2. Do records 0001 to 0005 already settle which signature algorithms and keys the service accepts? The notes don't say. If no record does, the security architect needs to decide, because "verifies" depends on it.
3. Why was this decided, and were other options weighed? The notes give neither, so the record has no Justification or Alternatives considered section.

Please check two things, because I had neither the code nor the text of the existing records:

- **Layer tags:** I tagged both rules `verify`. If `internal/server` builds the 401 response, ADR-0006 R2 also needs the tag `server`.
- **Conflicts:** I could not check whether a rule in records 0001 to 0005 decides the same cases differently.

## Request 2

### File: docs/adr/0006-take-signing-keys-from-the-jwks-of-trusted-key-sources.md

````markdown
# Take signing keys from the JWKS of trusted key sources, hold each key set for 5 minutes, and require `kid`

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. To verify a token, it needs the signing keys of
the key sources it trusts. A key source publishes its keys as a JSON Web Key Set (JWKS), and the `kid` field of a token
header identifies a key.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold a loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **trusted key source**: a key source listed in `<list of trusted key sources>`.
- **signing key**: a key that the service uses to verify the signature of a token.
- **key set**: the signing keys that the service loads from the JWKS of one trusted key source in one load.

### Rules

#### Key loading

- **R1** (`keys`). The service takes every signing key from the JWKS of a trusted key source.
- **R2** (`keys`). The service holds a loaded key set for 5 minutes: it does not load the JWKS of that trusted key source
  again during the 5 minutes after the load, and it does not use the key set after them.

#### Token header

- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A key that a trusted key source removes from its JWKS can still verify tokens for up to 5 minutes (R2). In return, the
  service does not load the JWKS for every token.

## Open points

- **O1.** Which key sources are trusted, and which file, setting, or existing record lists them? The answer replaces
  `<list of trusted key sources>` under Terms. The security architect decides. Affects R1 and R2.
- **O2.** Does a token whose `kid` is not in the held key set make the service load the JWKS again before the 5 minutes
  end? R2 assumes that it does not, so a token signed with a newly published key can fail for up to 5 minutes. The other
  answer is an early load. The security architect decides. Affects R2.
- **O3.** Does the service keep using a key set after 5 minutes when it cannot load the JWKS again? R2 assumes that it
  does not, so tokens from that key source cannot be verified until a load succeeds. The other answer is to use the old
  key set for a further limited time. The security architect decides. Affects R2.
````

### Message to the user

I wrote `docs/adr/0006-take-signing-keys-from-the-jwks-of-trusted-key-sources.md` with the status `Proposed`. All three choices are in one record because the security architect made them all and they change together.

Three questions for the security architect are open points in the record and block acceptance:

1. Which key sources are trusted, and where are they listed? The record has the placeholder `<list of trusted key sources>` until this is answered (ADR-0006 O1).
2. Should a token with an unknown `kid` trigger a reload before the 5 minutes end? I assumed not, which means that tokens signed with a newly published key can fail for up to 5 minutes (ADR-0006 O2).
3. If the JWKS cannot be loaded after 5 minutes, may the service keep using the old key set? I assumed not, which means that tokens from that source cannot be verified until a load succeeds (ADR-0006 O3).

One more question for you: why were these choices made, and were other options weighed? The notes give neither, so the record has no Justification or Alternatives considered section. The cost under Negative, that a removed key can still verify tokens for up to 5 minutes, is my inference from the 5-minute hold. Please confirm that the security architect accepts it.

Please check two things, because I had neither the code nor the text of the existing records:

- **Layer tags:** I tagged ADR-0006 R1 and ADR-0006 R2 `keys`, and ADR-0006 R3 `verify`. If `internal/server` builds the 401 response, ADR-0006 R3 also needs the tag `server`.
- **Conflicts:** I could not check whether a rule in records 0001 to 0005 decides the same cases differently, or whether one of them already defines a trusted key source.
