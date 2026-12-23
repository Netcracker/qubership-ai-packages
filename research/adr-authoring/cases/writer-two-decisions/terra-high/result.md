## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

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

- **R1** (`verify`, `server`). For every request token, the service verifies its signature before policy evaluation.
- **R2** (`verify`, `server`). When a request token's signature does not verify, the service refuses the token with
  HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification before policy evaluation (R1) prevents policy evaluation from relying on a token whose
signature has not been verified. The refusal response (R2) identifies a signature verification failure to the caller.

### Alternatives considered

The meeting notes do not record alternatives or why they were rejected.

## Consequences

Negative:

- Signature verification adds work before policy evaluation (R1).
````

### Message to the user

I drafted the token signature decision as ADR 0006. The health endpoint is a separate decision made by the platform team for a different reason. Should it have its own ADR covering `GET /healthz` and Kubernetes liveness?

The existing records were not available for review. Before acceptance, check ADRs 0001–0005 for overlapping rules or conflicts, and confirm the applicable layer tags against the code.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-signing-keys.md

````markdown
# Use JWKS for token signing keys

## Status

Proposed

## Context

The service checks request tokens before policy evaluation. Token verification needs signing keys from trusted key
sources.

## Decision

We will use the JWKS of each trusted key source for token signing keys, retain loaded key sets for 5 minutes, and
refuse tokens without a `kid` header.

### Rules

#### Signing keys

- **R1** (`keys`). For token verification, the service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service holds each loaded key set for 5 minutes.

#### Missing key identifier

- **R3** (`verify`, `server`). When a request token's header has no `kid`, the service refuses the token with HTTP 401
  and the reason code `TOKEN_KID_MISSING`.

### Justification

JWKS supplies the signing keys for token verification (R1). Holding a loaded key set (R2) permits reuse between loads.
The refusal response identifies a missing key identifier to the caller (R3). The meeting notes do not record why these
choices were preferred.

### Alternatives considered

The meeting notes do not record alternatives or why they were rejected.

## Consequences

Negative:

- A loaded key set can differ from the source's JWKS during its retention period (R2). The retention period permits
  reuse between loads.

## Open points

- **O1.** Does the 5-minute period in R2 require a reload at expiry, or only limit how long a loaded set may be used?
  The security architect decides.
````

### Message to the user

I kept the three key-handling choices in one ADR because the notes say they change together. The retention behavior in O1 needs a decision before the ADR can be accepted.

The existing records were not available for review. Before acceptance, check ADRs 0001–0005 for overlapping rules or conflicts, and confirm the applicable layer tags against the code.
