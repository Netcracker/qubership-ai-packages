## Request 1

### File: docs/adr/0006-verify-token-signatures.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will verify each token's signature before policy evaluation and refuse tokens whose signatures do not verify.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of every request token before evaluating policy for that token.
- **R2** (`verify`, `server`). When a request token's signature does not verify, the service refuses the token with HTTP
  401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I drafted the token-signature decision as ADR-0006. I propose a separate ADR for `GET /healthz`: the platform team made that decision, and it can change for a different reason. Would you like a separate ADR for the liveness endpoint?

The existing records were unavailable, so their rules could not be checked for overlap or precedence.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-verification.md

````markdown
# Use JWKS for token verification keys

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will use the JWKS of trusted key sources for token verification, hold loaded key sets for five minutes, and refuse
tokens without a `kid` header.

### Rules

#### Key handling

- **R1** (`keys`). For token verification, the service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service holds each loaded key set for 5 minutes.
- **R3** (`verify`, `server`). When a request token's header has no `kid`, the service refuses the token with HTTP 401
  and the reason code `TOKEN_KID_MISSING`.

## Open points

- **O1.** Does the five-minute period in R2 start when a key set is loaded, and may the service reload it before the
  period ends? The security architect decides.
````

### Message to the user

I drafted the three key-handling choices together as ADR-0006. The record remains Proposed until the security architect resolves ADR-0006 O1: when does the five-minute period start, and may the service reload a key set before it ends?

The existing records were unavailable, so their rules could not be checked for overlap or precedence.
