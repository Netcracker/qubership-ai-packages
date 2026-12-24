## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify every request token’s signature before policy evaluation and refuse tokens whose signatures fail verification

## Status

Proposed

## Context

The security architect decided how `token-gate` handles token signatures. Policy evaluation uses the claims in the
request token. A caller can alter those claims without a valid signature.

## Decision

We will verify every request token’s signature before policy evaluation. We will refuse tokens whose signatures fail
verification.

### Rules

#### Signature verification

- **R1** (`verify`). For every request token, the verifier checks the token’s signature. Policy evaluation starts only
  after the signature passes verification.

#### Refusal

- **R2** (`server`). When a request token’s signature fails verification, the server refuses the token with HTTP 401
  and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I drafted ADR-0006 for the security architect’s decision. I propose a separate ADR for the platform team’s Kubernetes liveness probe because the team can change the probe independently of token verification.

Would you like me to draft ADR-0007 for returning HTTP 200 on `GET /healthz` while the process runs, so Kubernetes can restart it when it stops responding?

## Request 2

### File: docs/adr/0006-cache-signing-keys-and-require-kid.md

````markdown
# Cache signing keys from trusted sources and require `kid` in token headers

## Status

Proposed

## Context

The security architect decided how `token-gate` handles signing keys for token verification. A trusted key source can
publish several signing keys in one JSON Web Key Set (JWKS). The `kid` header parameter identifies a key.

## Decision

We will cache signing keys from each trusted key source’s JWKS. We will refuse tokens whose headers omit `kid`.

### Rules

#### Signing keys

- **R1** (`keys`). For each trusted key source, the service takes the signing keys it uses for token verification
  from that source’s JWKS.
- **R2** (`keys`). The service caches each loaded JWKS for 5 minutes from the time it loads the set.

#### Missing key identifier

- **R3** (`verify`, `server`). When a token’s header omits `kid`, the service refuses the token with HTTP 401 and the
  reason code `TOKEN_KID_MISSING`.

## Consequences

Negative:

- If a trusted key source removes a signing key just after the service loads its JWKS, the service can still use
  that key for nearly 5 minutes. In return, the service can reuse the cached set across requests (R2).
````

### Message to the user

I kept the three choices in one proposed ADR-0006 because the security architect settled them together and changes to key handling affect all three.
