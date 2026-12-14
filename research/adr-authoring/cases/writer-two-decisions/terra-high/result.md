## Request 1

### File: docs/adr/0006-verify-token-signatures.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Security architect, account TBD: approves R1 and R2.

## Context

The service checks request tokens before policy evaluation. Token signatures provide a way to check whether a token has been altered.

## Decision

We will verify each token's signature before policy evaluation and refuse tokens whose signatures do not verify.

### Rules

#### Signature verification

- **R1** (`verify`). Before policy evaluation of a request, the service verifies the signature of the request's token.
- **R2** (`verify`, `server`). When a request's token signature does not verify, the service refuses the token with HTTP 401 and reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification prevents policy evaluation from relying on a token whose signature has not been checked (R1). Refusing a token whose signature does not verify gives the caller a defined failure result (R2).

### Alternatives considered

- **A1. Evaluate policy without verifying the token signature.** Rejected by R1: policy evaluation could rely on an altered token.

## Consequences

Negative:

- Signature verification adds work to request processing.
- A token whose signature cannot be verified is refused even if its claims would otherwise satisfy policy (R2).
````

### Message to the user

The notes contain two decisions with different owners and reasons to change. I drafted the signature-verification ADR and propose a separate ADR for the platform team's `GET /healthz` liveness decision.

Who owns the signature-verification ADR, and what is the security architect's GitHub account? The record remains proposed.

The existing ADRs and code were not supplied, so their rules and the layer assignments need review before this record is accepted.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-verification.md

````markdown
# Use trusted sources' JWKS for token verification

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Security architect, account TBD: approves R1 to R3.

## Context

Token verification needs signing keys and a way to identify a key for a token.

## Decision

We will use signing keys from trusted key sources' JWKS for token verification, retain loaded key sets for five minutes, and refuse tokens whose headers lack a `kid`.

### Rules

#### Signing keys

- **R1** (`keys`). For token verification, the service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service retains each loaded key set for five minutes after loading it.

#### Missing key identifier

- **R3** (`verify`, `server`). When a request's token header has no `kid`, the service refuses the token with HTTP 401 and reason code `TOKEN_KID_MISSING`.

### Justification

JWKS provides a source of signing keys for token verification (R1). Retaining a loaded key set reduces repeated retrievals (R2). A missing `kid` prevents key identification by that header value, so the service gives the caller a defined failure result (R3).

### Alternatives considered

- **A1. Retrieve a key set for every token.** Rejected by R2: repeated retrievals would add work to token verification.
- **A2. Accept a token header without a `kid`.** Rejected by R3: the header would not identify a signing key.

## Consequences

Negative:

- A change to a source's keys may not be reflected until its loaded key set is replaced (R2).
- Tokens without a `kid` are refused, including tokens from sources that use a single signing key (R3).

## Open points

- **O1.** Does the five-minute retention period permit an early refresh, or must the loaded key set remain in use for the full period? The security architect decides; this affects R2.
- **O2.** How are trusted key sources identified and approved? The security architect decides; this affects R1.
````

### Message to the user

The three choices are in one ADR because the security architect made them together and they change together.

Who owns the ADR, and what is the security architect's GitHub account? The record remains proposed until its open points are resolved.

The existing ADRs and code were not supplied, so their rules and the layer assignments need review before this record is accepted.
