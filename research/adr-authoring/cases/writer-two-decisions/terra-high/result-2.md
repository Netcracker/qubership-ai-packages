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

- **R1** (`verify`). For every request token, the service verifies its signature before policy evaluation.
- **R2** (`verify`, `server`). When a request token's signature does not verify, the service refuses the token with
  HTTP 401 and reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Signature verification before policy evaluation prevents a token with an invalid signature from reaching policy
evaluation (R1, R2).

### Alternatives considered

No alternatives were recorded in the meeting notes.

## Consequences

Negative:

- Signature verification adds work to request processing. That work checks the token before policy evaluation
  (R1).

## Open points

- **O1.** Which signature algorithms and keys count as valid for verification? The security architect decides
  whether an existing contract defines them or a separate decision is needed. This affects R1 and R2.
````

### Message to the user

The signature decision is recorded as a proposed ADR. O1 blocks acceptance.

The health endpoint is a separate decision made by the platform team for a different reason. Would you like a separate ADR for `GET /healthz`, returning HTTP 200 while the process runs so Kubernetes can restart it when it stops answering?

Before accepting the signature ADR, check records 0001–0005 for overlapping rules and precedence; their contents were not supplied.

## Request 2

### File: docs/adr/0006-use-jwks-for-signing-keys.md

````markdown
# Use trusted key sources' JWKS for token verification

## Status

Proposed

## Context

Token verification needs signing keys from trusted key sources. The key source, the lifetime of a loaded key set, and
the handling of a missing key identifier change together.

## Decision

We will use the JWKS of trusted key sources for token verification, retain loaded key sets for five minutes, and
refuse tokens whose headers lack a key identifier.

### Rules

#### Signing keys

- **R1** (`keys`). For token verification, the service obtains signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service holds each loaded key set for five minutes from the time it is loaded.

#### Key identifier

- **R3** (`verify`, `server`). When a request token's header has no `kid`, the service refuses the token with HTTP 401
  and reason code `TOKEN_KID_MISSING`.

### Justification

The trusted sources' JWKS provide the signing keys for verification (R1). Holding a loaded key set reduces how often
the service needs to load it (R2). Refusing a token without `kid` avoids selecting a key without that identifier (R3).

### Alternatives considered

No alternatives were recorded in the meeting notes.

## Consequences

Negative:

- A change to a source's keys may not be reflected in a loaded key set during its five-minute lifetime (R2). The
  lifetime reduces key-set loads.

## Open points

- **O1.** Does the five-minute lifetime start when loading succeeds, and may the service use a key set after five
  minutes if a reload fails? The security architect decides. This affects R2.
- **O2.** How are trusted key sources identified? The security architect decides whether an existing contract defines
  them or a separate decision is needed. This affects R1.
````

### Message to the user

The three choices are recorded together in one proposed ADR. O1 and O2 block acceptance.

Before accepting the ADR, check records 0001–0005 for overlapping rules and precedence; their contents were not supplied.
