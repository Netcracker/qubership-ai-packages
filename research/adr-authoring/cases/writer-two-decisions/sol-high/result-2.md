## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify every token's signature before policy evaluation

## Status

Proposed

## Context

The security architect decided which tokens can reach policy evaluation in `example/token-gate`. The service checks
the token that accompanies each request.

## Decision

We will require successful signature verification before evaluating policy for a request.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). For every request, the verifier checks the token's signature before policy evaluation.
  If the signature fails verification, the server skips policy evaluation and returns HTTP 401 with the reason code
  `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I propose a separate ADR for the platform team’s liveness decision. The team can change how Kubernetes detects an unresponsive process independently of the security architect’s signature requirements.

Should I draft ADR-0007 for `GET /healthz` returning HTTP 200 while the process runs, so Kubernetes can restart it when it stops responding?

## Request 2

### File: docs/adr/0006-handle-signing-keys-for-token-verification.md

````markdown
# Use trusted sources' JWKS for token verification and require `kid` in token headers

## Status

Proposed

## Context

The security architect decided how `example/token-gate` obtains and caches signing keys and how it handles tokens
that omit the key identifier. These choices change together when the service changes how it handles signing keys.

## Decision

We will use each trusted key source's JSON Web Key Set (JWKS) for token verification, cache the loaded key sets,
and require a key identifier in each token header.

### Rules

#### Signing keys

- **R1** (`keys`). For each trusted key source, the service obtains signing keys for token verification from that
  source's JWKS.
- **R2** (`keys`). The service caches each loaded key set for 5 minutes from the time it loads the set.

#### Missing key identifier

- **R3** (`verify`, `server`). If a token's header has no `kid` field, the verifier refuses the token and the server
  returns HTTP 401 with the reason code `TOKEN_KID_MISSING`.
````

### Message to the user

ADR-0006 records the signing key source, cache duration, and response to a missing `kid` together. The security architect settled all three choices, and the notes say they change together. I used the time each key set loads as the start of its 5-minute cache period.
