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

- **R1** (`verify`). The service verifies the signature of each request's token before evaluating policy for that request.
- **R2** (`verify`, `server`). When a token's signature does not verify, the service refuses the token with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

The notes contain two decisions made by different authorities. The ADR records signature verification. Would you like a separate ADR for the platform team's `GET /healthz` liveness decision?

The existing records were not available to check for overlapping rules or precedence. Please check ADRs 0001 through 0005 before accepting this record.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-verification.md

````markdown
# Use trusted key sources' JWKS for token verification

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will use trusted key sources' JWKS for token verification, hold loaded key sets for five minutes, and refuse tokens whose headers lack a `kid`.

### Rules

#### Key sources and retention

- **R1** (`keys`, `verify`). For token verification, the service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service holds each loaded key set for five minutes after it is loaded.

#### Missing key identifier

- **R3** (`verify`, `server`). When a token's header has no `kid`, the service refuses the token with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

## Open points

- **O1.** Does the five-minute period in R2 start when the key set finishes loading, as assumed, or at another time? The security architect decides.
````

### Message to the user

The three choices are recorded together because the notes say they change together. ADR-0006 O1 blocks acceptance until the security architect confirms when the five-minute period starts.

The existing records were not available to check for overlapping rules or precedence. Please check ADRs 0001 through 0005 before accepting this record.
