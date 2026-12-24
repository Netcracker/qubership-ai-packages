## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify every token signature before policy evaluation and refuse tokens with invalid signatures

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation. Policy evaluation can use claims that a caller has altered if the service skips signature verification.

## Decision

We will verify every token signature before policy evaluation and refuse any token whose signature fails verification.

### Rules

#### Signature verification

- **R1** (`verify`). For every request that carries a token, the verifier checks the token's signature before policy evaluation begins.
- **R2** (`verify`, `server`). If a token's signature fails verification, the service skips policy evaluation and refuses the request with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.
````

### Message to the user

I drafted ADR-0006 for the security architect’s decision. The platform team owns the Kubernetes liveness probe and can change it independently of token verification.

Should I draft ADR-0007 for the platform team’s decision to return HTTP 200 on `GET /healthz` while the process runs, so Kubernetes can restart the container if the service stops responding?

## Request 2

### File: docs/adr/0006-use-jwks-and-require-kid-for-token-verification.md

````markdown
# Use each trusted key source's JWKS for token verification, cache each key set for 5 minutes, and require `kid`

## Status

Proposed

## Context

A trusted key source can publish multiple signing keys in its JSON Web Key Set (JWKS). The `kid` field in a token header identifies the signing key.

## Decision

We will use the JWKS of each trusted key source for token verification and cache each loaded key set for 5 minutes. We will refuse tokens whose headers lack `kid`.

### Rules

#### Signing keys

- **R1** (`keys`). For each trusted key source, the service obtains the signing keys it uses for token verification from that source's JWKS.
- **R2** (`keys`). The service caches each trusted key source's JWKS for 5 minutes from the time it loads the key set.

#### Missing key identifier

- **R3** (`verify`, `server`). If a token's header lacks the `kid` field, the service refuses the request with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

## Consequences

Negative:

- If a trusted key source removes a signing key just after the service loads its JWKS, the service can still use that key for nearly 5 minutes. Caching avoids fetching the JWKS for every verification (R2).
````

### Message to the user

I drafted one proposed ADR because the security architect’s choices about the key source, cache duration, and missing `kid` change together. I used the time each key set loads as the start of its 5-minute cache period.
