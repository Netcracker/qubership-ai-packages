## Request 1

### File: docs/adr/0006-verify-token-signatures.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

## Context

Token Gate checks the token of each request before policy evaluation. The
security architect has decided how the service verifies token signatures.

## Decision

We will require successful signature verification before policy evaluation.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service successfully verifies the
  signature of every request's token before starting policy evaluation
  for that request.
- **R2** (`verify`, `server`). If a token's signature fails verification,
  the service refuses the token with HTTP 401 and reason code
  `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification establishes the integrity of signed token content
before policy evaluation uses it (R1). A distinct reason code lets
callers identify signature verification failures (R2).

### Alternatives considered

The meeting notes record no alternatives.

## Consequences

Negative:

- Signature verification adds computational work to each request that
  reaches policy evaluation (R1).
````

### Message to the user

ADR-0006 captures the security architect's decision.

The liveness probe has a different deciding authority and reason to change. I propose a separate ADR, `0007-provide-a-liveness-probe.md`, covering HTTP 200 on `GET /healthz` while the process runs so Kubernetes can detect an unresponsive process and restart it.

Would you like me to draft that record as well?

## Request 2

### File: docs/adr/0006-manage-signing-keys-with-jwks.md

````markdown
# Manage token signing keys through JWKS

## Status

Proposed

## Context

Token Gate checks the token of each request before policy evaluation.
Signature verification requires access to signing keys. The security
architect has decided how the service manages those keys.

## Decision

We will use cached JSON Web Key Sets (JWKS) from trusted key sources
and require a key identifier in each token header.

### Rules

#### Signing key retrieval and caching

- **R1** (`keys`). For each trusted key source, the service obtains
  signing keys for token verification exclusively from that source's JWKS.
- **R2** (`keys`). The service caches each loaded key set for 5 minutes
  from the time it is loaded.

#### Key identification

- **R3** (`verify`, `server`). If a token header lacks the `kid` field,
  the service refuses the token with HTTP 401 and reason code
  `TOKEN_KID_MISSING`.

### Justification

JWKS allows trusted key sources to publish and rotate signing keys (R1).
Caching reduces retrieval requests to those sources (R2). Requiring a
key identifier allows the verifier to identify the intended signing key
within the key set (R3).

### Alternatives considered

The meeting notes record no alternatives.

## Consequences

Positive:

- Trusted key sources can rotate signing keys without requiring a new
  service deployment (R1).

Negative:

- Changes to a source's JWKS may take up to 5 minutes to reach the
  service because of caching (R2).
- Tokens without a key identifier are refused, including those from
  clients that use a single signing key (R3).
````

### Message to the user

ADR-0006 captures all three choices in one record. The security architect decided them together, and they share a reason to change. Each requirement has its own numbered rule so it can be checked independently.
