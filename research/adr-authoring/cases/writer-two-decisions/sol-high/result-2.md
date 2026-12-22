## Request 1

### File: docs/adr/0006-verify-token-signatures.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

## Context

The service checks request tokens before policy evaluation. A token may contain claims that a party without the signing key has modified.

## Decision

We will require successful signature verification before policy evaluation and refuse tokens whose signatures fail verification.

### Terms

- **Token**: a token presented to the service as part of a request.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every token before policy evaluation. Policy evaluation starts only after signature verification succeeds.

#### Request refusal

- **R2** (`verify`, `server`). When a token fails signature verification, the service refuses the request with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification establishes the integrity of the signed token before policy evaluation uses its claims (R1). A dedicated reason code lets callers identify signature verification failures (R2).

### Alternatives considered

No alternatives were recorded.

## Consequences

Negative:

- Signature verification adds cryptographic work to each request before policy evaluation (R1).
````

### Message to the user

ADR-0006 records the security architect's token signature verification decision.

The platform team's liveness endpoint has a different deciding authority and reason to change. Shall I draft a separate ADR-0007, *Expose a liveness endpoint for Kubernetes*, covering `GET /healthz`, its HTTP 200 response, and process liveness?

## Request 2

### File: docs/adr/0006-signing-key-handling.md

````markdown
# Use JWKS and key identifiers for token verification

## Status

Proposed

## Context

Token verification requires signing keys. A key source can publish multiple signing keys and change its key set over time.

## Decision

We will obtain signing keys from the JWKS of trusted key sources, cache the key sets, and require the `kid` member in token headers.

### Terms

- **Trusted key source**: a key source designated as trusted for token verification.
- **JWKS**: a JSON Web Key Set published by a key source.
- **`kid`**: the key identifier member of a token header.

### Rules

#### Key acquisition and caching

- **R1** (`keys`). The service obtains the signing keys of each trusted key source from that source's JWKS for token verification.
- **R2** (`keys`). The service caches each loaded key set for 5 minutes from the time it loads the set.

#### Token header requirements

- **R3** (`verify`, `server`). When a token header lacks the `kid` member, the service refuses the request with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

### Justification

JWKS provides a standard representation of signing keys (R1). Caching reduces repeated requests to trusted key sources (R2). Requiring `kid` ensures that each admitted token supplies a key identifier (R3).

### Alternatives considered

No alternatives were recorded.

## Consequences

Negative:

- Changes to a source's signing keys may take up to 5 minutes to be reflected in its cached key set (R2).
- Clients must supply a token containing `kid` even when the trusted key source publishes a single signing key (R3).
````

### Message to the user

ADR-0006 captures all three requirements in one record because the security architect owns the decision and the requirements share the same reason to change. Each requirement has its own numbered rule for independent verification.
