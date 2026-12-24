## Request 1

### File: docs/adr/0006-verify-token-signatures.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will verify token signatures before policy evaluation and refuse tokens whose signatures do not verify.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of each request's token before policy evaluation.
- **R2** (`verify`, `server`). When a token's signature does not verify, the service refuses the token with HTTP 401
  and reason code `TOKEN_SIGNATURE_INVALID`.

## Open points

- **O1.** Does a program match the reason code in R2, or is it intended only for human readers? The security architect
  decides whether its exact text is part of the interface.
````

### Message to the user

The notes contain two decisions with different authorities: signature verification and the `GET /healthz` liveness endpoint. Would you like a separate ADR for the liveness decision?

The record is proposed. Please check the existing ADRs for overlapping rules and precedence conflicts before accepting it; their contents were not supplied.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-verification.md

````markdown
# Use JWKS for token verification

## Status

Proposed

## Context

The security architect decided the key handling choices together.

## Decision

We will use JWKS from trusted key sources for token verification, retain loaded key sets for five minutes, and require
a `kid` in the token header.

### Rules

#### Key handling

- **R1** (`keys`). For token verification, the service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service holds each loaded key set for five minutes.
- **R3** (`verify`, `server`). When a token header has no `kid`, the service refuses the token with HTTP 401 and reason
  code `TOKEN_KID_MISSING`.

## Open points

- **O1.** Does the five-minute period in R2 start when the key set is loaded, and does it set a maximum age before
  another load, a minimum retention period, or both? The security architect decides.
- **O2.** Does a program match the reason code in R3, or is it intended only for human readers? The security architect
  decides whether its exact text is part of the interface.
````

### Message to the user

The three choices belong in one record because the notes say they change together. The record is proposed pending the open points.

Please check the existing ADRs for overlapping rules and precedence conflicts before accepting it; their contents were not supplied.
