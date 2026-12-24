## Request 1

### File: docs/adr/0006-verify-token-signature-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. This record decides the check of the token's
signature.

## Decision

We will verify the signature of every token before policy evaluation and refuse a token whose signature does not verify.

## Rules

### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every token before policy evaluation. It refuses a
  token whose signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

## Open points

- **O1.** Which signing algorithms and keys can verify a signature under R1? The answers under consideration are that
  this record states them in further rules, or that another record decides them and this record cites it. The security
  architect decides. Affects R1.
````

### Message to the user

I wrote ADR-0006 for the signature check only.

**Proposed second record.** The `GET /healthz` decision belongs to the platform team and changes for a different reason than token verification, so I left it out. Do you want it as ADR-0007, "Answer `GET /healthz` with HTTP 200 while the process runs", in the layer `server`?

**Before acceptance**

- ADR-0006 O1 blocks `Accepted`: which algorithms and keys can verify a signature? If one of ADR-0001 to ADR-0005 already decides this, tell me which.
- The status is `Proposed` because the notes don't say the record is accepted.

**Please check**

- I couldn't read ADR-0001 to ADR-0005, so I haven't checked for overlapping or conflicting rules. **Related ADRs** is left out for now.
- I tagged ADR-0006 R1 with `verify` and `server`, assuming that `server` produces the HTTP response. Please confirm this against the code.
- The notes give no reasons or alternatives for the signature check, so the record has neither.

## Request 2

### File: docs/adr/0006-load-signing-keys-from-jwks-and-require-kid.md

````markdown
# Load signing keys from the JWKS of trusted key sources, hold them for 5 minutes, and require `kid`

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. Verifying a token's signature takes a signing key.
The source of the keys, how long the service holds them, and the handling of a token without `kid` change together when
the key handling changes.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold a loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **trusted key source**: a key source in `<list of trusted key sources>` (O1).
- **key set**: the signing keys that the service loads from the JWKS of one trusted key source.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys from the JWKS of each trusted key source and from nowhere else.
- **R2** (`keys`). The service holds a loaded key set for 5 minutes. During that time it uses the key set without loading
  it again, and after that time it does not use that loaded copy.

#### Token header

- **R3** (`verify`, `server`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A client whose tokens have no `kid` is refused, even where a key from a trusted key source signed the token (R3).
- A key that a trusted key source removes from its JWKS can stay in use for up to 5 minutes (R2).

## Open points

- **O1.** Which key sources are trusted? The answers under consideration are a fixed list in this record, a file in the
  repository with a rule for what qualifies a source, or a definition in another record. The security architect decides.
  Affects R1.
- **O2.** What does "holds a loaded key set for 5 minutes" require? R2 assumes that 5 minutes is both the period without
  a reload and the maximum age of a key set. The other answers under consideration are:
  - The service may reload earlier, for example for a `kid` that the key set does not contain.
  - The service may keep using an older key set when a reload fails.

  The security architect decides. Affects R2.
````

### Message to the user

I wrote all three choices as one record, ADR-0006, because one authority decided them and they change together.

**Questions for the security architect** (both block `Accepted`)

- ADR-0006 O1: Which key sources are trusted, or what makes a source trusted?
- ADR-0006 O2: Is 5 minutes a maximum age, a minimum time between reloads, or both? I wrote ADR-0006 R2 as both. Under that reading, a newly published key can be unavailable for up to 5 minutes. If a reload fails after that time, the old keys can't be used.

**Please check**

- I read the notes as excluding every other key source, so ADR-0006 R1 says "and from nowhere else". Tell me if that is too strict.
- I couldn't read ADR-0001 to ADR-0005, so I haven't checked for overlapping or conflicting rules. **Related ADRs** is left out for now.
- The layer tags are unverified against the code. ADR-0006 R3 assumes that `server` produces the HTTP response.
- The notes don't say how to refuse a token whose `kid` matches no key, so the record sets no response or reason code for that case. Should it?
- The status is `Proposed` because the notes don't say the record is accepted.
