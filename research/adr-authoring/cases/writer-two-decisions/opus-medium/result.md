## Request 1

### File: docs/adr/0006-verify-token-signature-before-policy-evaluation.md

````markdown
# Verify the signature of every request's token before policy evaluation

## Status

Proposed

## Context

example/token-gate checks the token of each request before policy evaluation. Policy evaluation decides on the claims
that the token carries. The signature is the only part of a token that shows which issuer wrote those claims. Without a
verified signature, any client can write the claims it wants into a token.

## Decision

We will verify the signature of the token of every request before policy evaluation, and refuse a request whose token
signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Terms

- **token**: the token that a request carries and that the service checks before policy evaluation.
- **verified signature**: a signature of a token that the service checks against a signing key it trusts and finds
  valid, made with an algorithm that R3 accepts. Which signing keys the service trusts is open (O2).
- **unverified token**: a token that has no verified signature. This includes a token with no signature and a token that
  the service cannot parse.

### Rules

#### Order of the checks

- **R1** (`server`, `verify`). The service verifies the signature of the token of every request before policy
  evaluation, and passes no request with an unverified token to policy evaluation.

#### Refusal

- **R2** (`server`, `verify`). The service answers a request with an unverified token with HTTP 401 and the reason code
  `TOKEN_SIGNATURE_INVALID`.

#### Signature algorithms

- **R3** (`verify`). The service counts a signature as verified only where the token's signing algorithm is one of
  `<accepted algorithms>`.

### Implementation notes

Adds no requirement. Run the signature check in the request handling of `server` ahead of the call to policy
evaluation, rather than in each route. That way, a new route cannot reach policy evaluation without the check.

### Justification

Policy evaluation relies on the claims it reads. When the service checks the signature first, policy evaluation reads
only claims that an issuer signed (R1). A fixed status and reason code let a client tell a token with a bad signature
apart from a request that policy evaluation refuses (R2). Without a fixed set of algorithms, a token that names `none`,
or an algorithm its issuer never uses, could pass as verified (R3).

### Alternatives considered

- **A1. Verify the signature only on routes that policy evaluation marks as protected.** Rejected by R1: a route that
  nobody marked would pass unsigned claims to policy evaluation.

## Consequences

Negative:

- Every request pays for one signature check before policy evaluation, including requests that policy evaluation would
  allow for any caller (R1). This cost means that no claim reaches policy evaluation unsigned.
- A request with an unverified token gets HTTP 401, even where policy evaluation would have allowed it (R2).

## Open points

- **O1.** Which signing algorithms R3 accepts. Possible answers are a fixed list, such as `RS256` and `ES256`, or the
  algorithm that each trusted signing key declares in its `alg` parameter. The security architect decides. This affects
  R3, and through the term "verified signature", R1 and R2.
- **O2.** Which signing keys the service trusts when it checks a signature. Possible answers are a list of keys in the
  service's configuration, or the key sets of trusted key sources in a record of its own about key handling. The
  security architect decides. This affects the term "verified signature", and through it R1 and R2.
- **O3.** Where the HTTP 401 response carries the reason code. This record assumes that it goes where the service's
  other refusals carry their reason codes. Other possible answers are a named field of a JSON response body or a
  response header. The security architect decides, together with the owners of the service's clients. This affects R2.
````

### Message to the user

I wrote ADR-0006 about signature verification only. The `GET /healthz` decision is a separate decision. The platform
team made it rather than the security architect, it exists so that Kubernetes can restart the service, and it would
change for a different reason. So it belongs in a record of its own. Should I write it as ADR-0007, "Answer `GET
/healthz` with HTTP 200 while the process runs", with the layer tag `server`?

The record stays `Proposed` until O1 (accepted signature algorithms), O2 (which signing keys the service trusts), and
O3 (where the response carries the reason code) are answered.

Questions:

- Does any of ADR-0001 to ADR-0005 decide the response to a token that fails a check, or a reason code for that case?
  If one does, R2 needs a precedence clause: an exception in that record if it's `Proposed`, or a replacement if it's
  accepted.
- I tagged R1 and R2 `server` and `verify`, and R3 `verify`, without reading the code. Please confirm that `internal/server`
  writes the 401 response and `internal/verify` checks the signature.
- The notes give no reasons and no rejected designs. The Justification and A1 are my reading. Could the security
  architect confirm them or replace them?

## Request 2

### File: docs/adr/0006-take-signing-keys-from-jwks-of-trusted-key-sources.md

````markdown
# Take token signing keys from the JWKS of trusted key sources

## Status

Proposed

## Context

example/token-gate checks the token of each request before policy evaluation, and the signature check needs the keys
that signed the tokens. A key source publishes its current signing keys as a JSON Web Key Set (JWKS, RFC 7517), in which
each key can carry a key ID, `kid`. A token names the key that signed it in the `kid` parameter of its JOSE header
(RFC 7515, section 4.1.4). The choice of key source, the lifetime of a loaded key set, and the handling of a token with
no `kid` change together whenever the key handling changes.

## Decision

We will take signing keys from the JWKS of each trusted key source, use a loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **token**: the token that a request carries and that the service checks before policy evaluation.
- **trusted key source**: a key source that is a member of the named set `trusted-key-sources`, kept in
  `<trusted key sources location>` (O1).
- **key set**: the JWKS that the service loads from one trusted key source.
- **token without `kid`**: a token whose JOSE header has no `kid` parameter.

### Rules

#### Key sources

- **R1** (`keys`). The service takes the keys it verifies token signatures with only from the key set of a trusted key
  source, and from no other source.

#### Lifetime of a key set

- **R2** (`keys`). The service uses a key set for 5 minutes after it loads it and does not load that key set again in
  that time. Once the 5 minutes end, the service uses that key set for no verification.

#### Tokens without `kid`

- **R3** (`verify`, `server`). The service refuses a request whose token is a token without `kid` with HTTP 401 and the
  reason code `TOKEN_KID_MISSING`.

### Implementation notes

Adds no requirement. Keep one key set per trusted key source, together with the time it was loaded, and look up the key
for a token by its `kid` in the key set that is in use. Refuse a token without `kid` before the key lookup.

### Justification

A key source rotates its keys by publishing a new JWKS. The service then picks up the new keys without a change or a
deployment of its own (R1). Because the service takes keys from trusted key sources only, a token cannot bring its own
key (R1). The 5-minute lifetime limits how long a key that a source removes stays usable. It also keeps the service from
loading a key set for every request (R2). A `kid` names one key in the key set, so the service checks a signature
against one key instead of each key in turn (R3).

### Alternatives considered

- **A1. Load the key from the URL in the token's `jku` header parameter, or use the key in its `jwk` header
  parameter.** Rejected by R1: the token's sender would then choose the key that verifies the token.
- **A2. Load the key set for every request.** Rejected by R2: every request would wait for a call to a key source and
  add load to it.
- **A3. Try each key of the key set when the token has no `kid`.** Rejected by R3: the number of checks per token would
  grow with the size of the key set.

## Consequences

Negative:

- A key that a source removes from its JWKS stays usable for up to 5 minutes (R2). This delay is the price of one load
  per key set every 5 minutes instead of one load per request.
- The service refuses tokens from an issuer that leaves `kid` out of its tokens, even where the key set of a trusted key
  source holds the key that signed them (R3).

## Open points

- **O1.** Where the set `trusted-key-sources` is kept, and who approves a new member. One possible answer is a file in
  the repository, which would add a rule that requires a `CODEOWNERS` entry for the security architect on that file.
  Another is a setting of each deployment. The security architect decides. This affects R1 through the term "trusted key
  source".
- **O2.** What the service does with a token whose `kid` matches no key in the key set in use before the 5 minutes end.
  One possible answer is to load the key set again at once, as an exception to R2 with a minimum interval between
  loads. Another is to refuse the token and wait for the next load. The security architect decides. This affects R2.
- **O3.** Where the HTTP 401 response carries the reason code. This record assumes that it goes where the service's
  other refusals carry their reason codes. Other possible answers are a named field of a JSON response body or a
  response header. The security architect decides, together with the owners of the service's clients. This affects R3.
````

### Message to the user

I wrote all three choices as one record, ADR-0006. One authority made them, and they change together, so they are one
decision. The record stays `Proposed` until O1 (where `trusted-key-sources` is kept and who approves a member), O2 (a
`kid` that the key set in use doesn't contain), and O3 (where the response carries the reason code) are answered.

Questions:

- Does any of ADR-0001 to ADR-0005 decide the response to a token whose signature can't be verified, for example with
  another reason code? A token without `kid` would fall under that rule and under R3. The other rule then needs an
  exception that points at R3 if its record is `Proposed`, or a replacement if it's accepted.
- Where does the service get its signing keys today? If it trusts keys from somewhere other than a JWKS, R1 changes what
  an existing installation trusts. The record then needs a rule that says what an installation gets on upgrade.
- I tagged R1 and R2 `keys` and R3 `verify` and `server` without reading the code. Please confirm that `internal/keys`
  loads the key sets and `internal/server` writes the 401 response.
- The notes give no reasons and no rejected designs. The Justification and A1 to A3 are my reading. Could the security
  architect confirm them or replace them?
