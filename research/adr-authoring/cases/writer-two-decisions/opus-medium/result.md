## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. Until the signature of a token verifies, nothing
shows that the issuer wrote its content: any caller can compose or alter a token.

## Decision

We will verify the signature of every token before policy evaluation and refuse a token whose signature does not verify.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every token before policy evaluation of the request
  that carries the token.
- **R2** (`verify`, `server`). When the signature of a token does not verify, the service refuses the request that
  carries the token with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I drafted ADR-0006, which covers the signature decision only. Your notes hold two decisions, made by different authorities for different reasons, so the `/healthz` decision belongs in its own record.

**Proposed second record:** "Answer `GET /healthz` with HTTP 200 while the process runs", decided by the platform team, in the layer `server`. Its context would be that Kubernetes restarts the service when it stops answering. I have not written it. Do you want me to?

Before you merge ADR-0006:

- **Has the team signed off on it?** I left the status at `Proposed`. It has no open points, so if the team has accepted it, give me the acceptance date and I will set `Accepted`.
- **Are the layer tags right?** I have not seen the code, so I tagged ADR-0006 R1 and ADR-0006 R2 with both `verify` and `server`. If one layer alone produces the result, drop the other tag.
- **Do records 0001 to 0005 already cover this?** I could not read them. Check them for a rule on token signatures or HTTP 401 responses that conflicts with ADR-0006, and for metadata fields such as Owner that this record should also have.

## Request 2

### File: docs/adr/0006-take-signing-keys-from-trusted-jwks.md

````markdown
# Take signing keys from trusted JWKS, hold them for 5 minutes, and require a `kid`

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation, and it needs signing keys to verify a token. A key
source publishes its keys as a JSON Web Key Set (JWKS). The `kid` header parameter identifies the key that signed a
token, and [RFC 7515, section 4.1.4](https://www.rfc-editor.org/rfc/rfc7515#section-4.1.4) makes it optional.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold a loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **trusted key source**: a key source whose keys the service accepts for token verification. O1 asks which key sources
  these are.
- **key set**: the keys that one load of the JWKS of one trusted key source returns.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys from the JWKS of each trusted key source, and from nowhere else.
- **R2** (`keys`). The service holds a loaded key set for 5 minutes after the load, and then stops using it.

#### Key identifier

- **R3** (`verify`, `server`). When the header of a token has no `kid`, the service refuses the request that carries the
  token with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A key that a trusted key source withdraws can still verify tokens for up to 5 minutes (R2).
- A token without a `kid` is refused even though RFC 7515 allows it, so an issuer that omits `kid` has to add it (R3).

## Open points

- **O1.** Which key sources are trusted, and where is that set defined? No answer is proposed yet. The security
  architect decides. Affects R1.
- **O2.** Does R1 exclude every other origin of signing keys, such as a key in the service's configuration? The rule
  assumes that it does; the alternative is to allow other origins and name them. The security architect decides.
  Affects R1.
````

### Message to the user

I drafted ADR-0006 as one record. One authority made all three choices, and they change together, so I did not split them. The status is `Proposed`, because two open points block acceptance.

Questions for the security architect:

1. **Which key sources are trusted, and where is that set defined?** (ADR-0006 O1) The notes do not say. If one of the records 0001 to 0005 defines it, the term should point there and the open point can go.
2. **Is JWKS the only allowed origin of signing keys?** (ADR-0006 O2) I assumed so and wrote "and from nowhere else" into ADR-0006 R1.

Please also check:

- **The 5 minutes:** I read "holds for 5 minutes" as a limit too, so ADR-0006 R2 has the service stop using a key set after that time, even if a reload fails. Is that what was decided?
- **Layer tags:** I have not seen the code. I tagged ADR-0006 R3 with both `verify` and `server`; if one layer alone produces the refusal, drop the other tag.
- **Existing records:** I could not read records 0001 to 0005. Check them for a rule on signing keys, key caching, or HTTP 401 responses that conflicts with ADR-0006, and for metadata fields such as Owner that this record should also have.

The two costs under **Negative** are my inferences from the rules and RFC 7515, not from your notes. Remove or correct them if the architect sees them differently.
