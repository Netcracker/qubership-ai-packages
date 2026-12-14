## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The security architect (`<security architect GitHub account>`) decides the signature verification requirements (R1, R2).

## Context

The service checks the token presented with each request. A caller can submit a token whose claims have changed since it was signed.

## Decision

We will verify request token signatures before policy evaluation and refuse requests whose token signatures fail verification.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every token presented with an incoming request before it evaluates policy for that request.
- **R2** (`server`). When a request token's signature fails verification, the server refuses the request with HTTP 401 and reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Verifying the signature first protects policy decisions from claims that were altered after signing (R1, R2). The reason code lets clients distinguish a signature failure from other HTTP 401 responses (R2).

### Alternatives considered

- **A1. Verify signatures only for requests that policy allows.** R1 rules out this order because policy evaluation would receive unverified claims.

## Consequences

**Negative**

- Requests that policy would deny still incur the cost of signature verification (R1).
````

### Message to the user

ADR 0006 covers the security architect’s signature verification decision. I propose a separate ADR for the platform team’s decision to return HTTP 200 on `GET /healthz` while the process runs. That endpoint lets Kubernetes restart the container if its liveness probe stops receiving responses. Would you like me to draft that ADR?

Which GitHub accounts should I list for the owner and the security architect of ADR 0006?

## Request 2

### File: docs/adr/0006-use-trusted-jwks-for-token-verification.md

````markdown
# Use cached JWKS from trusted key sources and require `kid` for token verification

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The security architect (`<security architect GitHub account>`) decides the key handling requirements (R1, R2, R3).

## Context

Key sources can rotate their signing keys independently of the service. A token header can carry a key identifier that helps the verifier select a signing key.

## Decision

We will verify tokens using cached signing keys from the JWKS of trusted key sources. We will refuse tokens whose headers lack `kid`.

### Terms

- A **trusted key source** is a source designated as eligible to supply signing keys for token verification.
- A **JWKS** is the JSON Web Key Set that a key source publishes.

### Rules

#### Signing keys

- **R1** (`keys`). For token verification, the service obtains signing keys exclusively from the JWKS of trusted key sources.
- **R2** (`keys`). The service caches each trusted key source's JWKS for 5 minutes after loading it.

#### Key identifier

- **R3** (`verify`, `server`). When a request token's header lacks `kid`, the service refuses the request with HTTP 401 and reason code `TOKEN_KID_MISSING`.

### Justification

Using JWKS lets a trusted key source rotate its signing keys without a service release (R1). Caching reduces requests to key sources during token verification (R2). The reason code identifies the missing header field so clients can diagnose the refusal (R3).

### Alternatives considered

- **A1. Use a manually maintained list of signing keys.** R1 rules this out because each trusted key source supplies its signing keys through JWKS.
- **A2. Accept a token without `kid` if any key in the JWKS verifies its signature.** R3 requires refusal when the header lacks `kid`.

## Consequences

**Negative**

- A key removed from a trusted source's JWKS can remain available for verification until the cached set expires (R2).
- Clients whose tokens lack `kid` need replacement tokens from their issuer (R3).
````

### Message to the user

ADR 0006 records the JWKS source, the five-minute cache duration, and the missing-`kid` response together because those choices change together.

Which GitHub accounts should I list for the owner and the security architect?
