## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The security architect (`<security architect GitHub account>`) decided R1 and R2.

## Context

Clients submit tokens to `example/token-gate` with their requests. Policy evaluation can use claims from those tokens to make access decisions.

## Decision

We will verify every request token’s signature before policy evaluation and refuse requests whose token signature fails verification.

### Terms

- A **request token** is any token submitted to authenticate an incoming request.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of every request token before evaluating policy for the request.
- **R2** (`verify`, `server`). If a request token’s signature fails verification, the server refuses the request before policy evaluation and returns HTTP 401 with reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification establishes the integrity of token claims before policy can use them (R1). A distinct reason code lets clients identify signature failures among HTTP 401 responses (R2).

### Alternatives considered

- **A1. Evaluate policy first and verify signatures only for requests that policy allows.** R1 rules out this order because a token with an invalid signature could influence policy evaluation.

## Consequences

Negative:

- The service spends time verifying signatures even for requests that policy would deny (R1).
````

### Message to the user

ADR-0006 records the security architect’s signature verification decision. Would you like a separate ADR for the platform team’s decision to return HTTP 200 from `GET /healthz` while the process is running, so Kubernetes can restart the container when the probe stops receiving a response?

Which GitHub accounts should I list for the owner of ADR-0006 and the security architect?

## Request 2

### File: docs/adr/0006-use-jwks-and-key-ids-for-token-verification.md

````markdown
# Use JWKS and key IDs for token verification

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The security architect (`<security architect GitHub account>`) decided R1 through R3.

## Context

Trusted key sources can publish several signing keys and rotate those keys independently of the service. The verifier needs to select a key for each token it checks.

## Decision

We will use the JWKS of trusted key sources for token verification, cache the loaded key sets, and require a `kid` in each token header.

### Terms

- A **JWKS** is a JSON Web Key Set.
- A **trusted key source** is a source designated as trusted for token verification.

### Rules

#### Signing keys

- **R1** (`keys`). The key loader obtains signing keys for token verification exclusively from the JWKS that each trusted key source publishes.
- **R2** (`keys`). The key loader caches each JWKS it loads for token verification for 5 minutes from the time it loads the set.

#### Token headers

- **R3** (`verify`, `server`). If a token submitted for request authentication has no `kid` in its header, the server refuses the request and returns HTTP 401 with reason code `TOKEN_KID_MISSING`.

### Justification

A trusted key source can publish rotated keys independently of service releases (R1). Reusing a loaded set reduces requests to the key source and limits how long the service uses a snapshot of its keys (R2). Requiring `kid` gives the verifier a key identifier for lookup (R3).

### Alternatives considered

- **A1. Try each signing key when a token header has no `kid`.** R3 rules out this fallback. Trying each key would make the work required to verify a token without a key ID grow with the size of the key set.

## Consequences

Negative:

- A key removed from a trusted source’s JWKS can remain available for verification until the cached set expires (R2).
````

### Message to the user

ADR-0006 records the JWKS source, five-minute cache lifetime, and missing-`kid` response together because the security architect changes them as one decision. Which GitHub accounts should I list for the ADR owner and the security architect?
