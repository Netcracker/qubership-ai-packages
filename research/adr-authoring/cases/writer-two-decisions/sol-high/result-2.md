## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify every token signature before policy evaluation and reject tokens that fail verification

## Status

Proposed

## Context

The service checks the token on each request. A caller can alter the claims in a token without producing a valid
signature for the altered claims.

## Decision

We will verify every token signature before policy evaluation and reject the request if verification fails.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). For every request, the service verifies the token's signature before it evaluates policy
  and proceeds to policy evaluation only if the signature verifies.
- **R2** (`verify`, `server`). If the token's signature fails verification, the service rejects the request with
  HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Verifying the signature first keeps policy evaluation from relying on claims that a caller altered after the token
was signed (R1).
````

### Message to the user

I drafted ADR-0006 for the security architect’s decision on token signatures. I propose a separate ADR for the platform team’s liveness decision because the team can change how Kubernetes detects an unresponsive process independently of token verification.

Would you like me to draft ADR-0007 for `GET /healthz`, which returns HTTP 200 while the process runs so Kubernetes can restart it if it stops responding?

## Request 2

### File: docs/adr/0006-use-jwks-and-require-kid-for-token-verification.md

````markdown
# Use cached JWKS from trusted key sources and require `kid` for token verification

## Status

Proposed

## Context

A trusted key source can publish several signing keys in a JSON Web Key Set (JWKS). The `kid` field in a token
header identifies the signing key.

## Decision

We will use the JWKS of each trusted key source for token verification, cache each loaded key set, and reject
tokens whose headers omit `kid`.

### Rules

#### Signing keys

- **R1** (`keys`). For token verification, the service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service caches each JWKS for 5 minutes from the time it loads the key set.

#### Missing key identifier

- **R3** (`verify`, `server`). If a token's header has no `kid` field, the service rejects the request with HTTP 401
  and the reason code `TOKEN_KID_MISSING`.

## Consequences

Negative:

- If a trusted key source removes a signing key just after the service loads its JWKS, the service can still use
  that key for up to 5 minutes. Caching lets the service reuse the key set across requests without fetching it
  for each request (R2).
````

### Message to the user

I drafted ADR-0006 as one proposed record. The security architect’s choices about where to get signing keys, how long to cache them, and how to handle a missing `kid` change together.
