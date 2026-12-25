## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will verify the signature of every token before policy evaluation, and refuse a token whose signature does not
verify.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every token before policy evaluation, and refuses a
  token whose signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

## Open points

- **O1.** Which reason code does a token with no signature get, such as a JWT whose `alg` is `none`? R1 assumes that the
  signature of such a token does not verify, so the token gets `TOKEN_SIGNATURE_INVALID`. The alternative is a separate
  reason code. The security architect decides. Affects R1.
````

### Message to the user

I drafted `docs/adr/0006-verify-token-signatures-before-policy-evaluation.md` for the signature decision only. **The `GET /healthz` decision is not in it.** Your notes hold two decisions: the security architect settled one and the platform team the other, and they would change for different reasons.

I propose a second record, "Answer `GET /healthz` with HTTP 200 while the process runs", under the next free number.

The signature record is `Proposed`. ADR-0006 O1 must be settled before it can be accepted.

Questions:

1. Should I write the `/healthz` record? If so, does that endpoint answer without a token? The service checks the token of each request, and a Kubernetes probe might not send one.
2. For the security architect (ADR-0006 O1): should a token with no signature get `TOKEN_SIGNATURE_INVALID`, as I assumed, or its own reason code?
3. Why was this decision made, and were other options weighed? The notes don't say, so the record has no Justification or Alternatives considered section.

Please check two things, because I had only the notes and not the code or the existing records:

- **Layers:** I tagged ADR-0006 R1 with `verify` for the check and `server` for the HTTP response.
- **Conflicts:** I could not compare ADR-0006 R1 with the rules in records 0001 to 0005.

## Request 2

### File: docs/adr/0006-take-signing-keys-from-the-jwks-of-trusted-key-sources.md

````markdown
# Take signing keys from the JWKS of trusted key sources, hold them for 5 minutes, and require a `kid`

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. Token verification needs the signing keys of the
key sources that the service trusts.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold each loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **JWKS**: a JSON Web Key Set, as [RFC 7517](https://www.rfc-editor.org/rfc/rfc7517) defines it.
- **key set**: the signing keys that the service gets from one load of the JWKS of one trusted key source.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys for token verification from the JWKS of each trusted key source, and
  from nowhere else.
- **R2** (`keys`). The service holds a key set for 5 minutes after loading it. The service takes keys from the held key
  set during those 5 minutes, and does not use that key set after them.

#### Token header

- **R3** (`verify`, `server`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A key that a trusted key source removes from its JWKS can still verify tokens for up to 5 minutes (R2). In return, the
  service does not load the JWKS for every token.
- The service refuses a token without a `kid` even if its signature is valid (R3), although
  [RFC 7515, section 4.1.4](https://www.rfc-editor.org/rfc/rfc7515#section-4.1.4) makes `kid` optional.

## Open points

- **O1.** What makes a key source trusted, and where are the trusted key sources listed? The answer is either a
  definition in this record or a pointer to the record that already owns the term. The security architect decides.
  Affects R1.
- **O2.** May signing keys also come from somewhere other than a JWKS, such as a local key file? R1 assumes that they may
  not. The alternative is to name each other permitted source in R1. The security architect decides. Affects R1.
- **O3.** Does the 5-minute period have exceptions? R2 assumes that it has none. One alternative is to load the JWKS early
  when the held key set has no key for the `kid` of a token. Another is to keep using the held key set after 5 minutes
  when a new load fails. The security architect decides. Affects R2.
````

### Message to the user

I drafted `docs/adr/0006-take-signing-keys-from-the-jwks-of-trusted-key-sources.md`. It covers all three choices in one record, because the security architect settled them together and they change together. Each choice has its own rule: ADR-0006 R1 for the key source, ADR-0006 R2 for the 5 minutes, and ADR-0006 R3 for the missing `kid`.

The record is `Proposed`. Three open points must be settled before it can be accepted.

Questions for the security architect:

1. **ADR-0006 O1:** What makes a key source trusted, and where is the list kept? If one of records 0001 to 0005 already defines this, tell me which one and I will point to it.
2. **ADR-0006 O2:** Is the JWKS the only permitted source of signing keys? I assumed that it is.
3. **ADR-0006 O3:** Is the 5-minute period strict? I assumed that it is, with two effects:
   - After a key rotation, tokens signed with a new key can be refused for up to 5 minutes.
   - If a new load fails after the 5 minutes, the service has no keys for that source until a load succeeds.

One more question for you: why were these choices made, and were other options weighed? The notes don't say, so the record has no Justification or Alternatives considered section. The two costs under Consequences are my own reading of the rules, so please confirm that the team accepts them.

Please check two things, because I had only the notes and not the code or the existing records:

- **Layers:** I tagged ADR-0006 R3 with `verify` for the check and `server` for the HTTP response.
- **Conflicts:** I could not compare the new rules with those in records 0001 to 0005.
