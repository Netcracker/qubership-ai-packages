## Request 1

### File: docs/adr/0006-verify-token-signatures.md

````markdown
# Verify token signatures before policy evaluation

## Status

Proposed

### Owner

<GitHub account to be assigned>

### Participants and approvers

- Security architect, <GitHub account to be supplied>: decides token signature verification.

## Context

The service checks request tokens before policy evaluation. Policy evaluation depends on information supplied in those tokens.

## Decision

We will verify token signatures before policy evaluation and refuse tokens whose signatures do not verify.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of every request token before it evaluates policy for that request.
- **R2** (`verify`, `server`). When a request token's signature does not verify, the service refuses the token with HTTP 401 and reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification prevents policy evaluation from relying on a token whose signature has not been verified (R1). The refusal gives the caller a defined outcome when verification fails (R2).

### Alternatives considered

- **A1. Evaluate policy without verifying the token signature first.** Rejected by R1: policy evaluation could rely on a token whose signature has not been verified.

## Consequences

Negative:

- Signature verification adds work to request processing.
````

### Message to the user

The signature decision is recorded as a proposal. The platform team's `/healthz` decision has a different owner and purpose, so it belongs in a separate ADR. Should that record be written separately?

Who owns the signature ADR, and what are the security architect's GitHub account and approver details? Please also check ADRs 0001–0005 for overlapping rules and the code for the layer tags; neither was available in the supplied repository facts.

## Request 2

### File: docs/adr/0006-use-jwks-for-token-verification.md

````markdown
# Use trusted sources' JWKS for token verification

## Status

Proposed

### Owner

<GitHub account to be assigned>

### Participants and approvers

- Security architect, <GitHub account to be supplied>: decides key handling for token verification.

## Context

Token signature verification needs signing keys associated with trusted key sources. A token header can identify a signing key with `kid`.

## Decision

We will use the JWKS of trusted key sources for token verification, retain loaded key sets for five minutes, and refuse tokens whose headers have no `kid`.

### Rules

#### Key sources and retention

- **R1** (`keys`). For token verification, the service obtains signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service retains each loaded key set for five minutes.

#### Token headers

- **R3** (`verify`, `server`). When a request token's header has no `kid`, the service refuses the token with HTTP 401 and reason code `TOKEN_KID_MISSING`.

### Justification

The JWKS supplies signing keys for token verification (R1). Retaining a loaded key set limits how often it needs to be loaded (R2). Requiring `kid` gives a token a key identifier for verification (R3).

### Alternatives considered

- **A1. Accept a token header without `kid`.** Rejected by R3: the token would have no key identifier in its header.

## Consequences

Negative:

- Retaining a loaded key set can delay the service's observation of changes to a source's keys.

## Open points

- **O1.** Which sources count as trusted key sources, and how are they identified? The security architect decides; the answer affects R1.
- **O2.** Does the five-minute period start when a key set is loaded, and may a key set be refreshed or discarded earlier? The security architect decides; the answer affects R2.
- **O3.** If a token has no `kid` and also meets another refusal condition, which reason code takes precedence? The security architect decides; the answer affects R3.
````

### Message to the user

The three key-handling choices are recorded together because the notes say they change together. The record remains proposed until its open points are resolved.

Who owns the ADR, and what are the security architect's GitHub account and approver details? Please also check ADRs 0001–0005 for overlapping rules and the code for the layer tags; neither was available in the supplied repository facts.
