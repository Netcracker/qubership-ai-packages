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

- **R1** (`verify`). The service verifies the signature of every request token before policy evaluation.
- **R2** (`verify`, `server`). When a request token's signature does not verify, the service refuses the token with
  HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

The notes contain two decisions made by different authorities. This draft records signature verification. Would you like a separate ADR for the platform team's `GET /healthz` liveness decision?

The draft remains Proposed. The existing records and code were not supplied, so their rules, the layer tags, and any precedence conflicts still need checking before acceptance.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-verification.md

````markdown
# Use trusted key sources' JWKS for token verification

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation.

## Decision

We will use trusted key sources' JWKS for token verification, retain loaded key sets for a fixed period, and refuse
tokens without a key identifier.

### Rules

#### Signing keys

- **R1** (`keys`, `verify`). For token verification, the service takes signing keys from the JWKS of each trusted
  key source.
- **R2** (`keys`). The service holds each loaded key set for 5 minutes from the time it loads the set.

#### Missing key identifier

- **R3** (`verify`, `server`). When a request token's header has no `kid`, the service refuses the token with
  HTTP 401 and the reason code `TOKEN_KID_MISSING`.

## Open points

- **O1.** For R2, should the 5-minute period start when the key set is loaded, as the rule assumes, or at another
  event? The security architect decides.
- **O2.** For R2, what should the service do when the 5-minute period ends: reload the key set before using it again,
  or use another refresh policy? The security architect decides.
````

### Message to the user

The three choices belong in one ADR because the security architect made them together and they change together.

The draft remains Proposed until the security architect resolves the cache timing and refresh questions in ADR-0006 O1 and ADR-0006 O2. The existing records and code were not supplied, so their rules, the layer tags, and any precedence conflicts still need checking before acceptance.
