## Request 1

### File: docs/adr/0006-verify-token-signature-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation and refuse an invalid signature with HTTP 401

## Status

Proposed

## Context

The service checks the token of each request before it evaluates policy.

## Decision

We will verify the signature of the token of every request before policy evaluation, and we will refuse a token whose
signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of the token of every request before it evaluates policy for
  that request.
- **R2** (`verify`, `server`). The service answers a request whose token has a signature that does not verify with
  HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`, and does not evaluate policy for that request.

### Justification

Verifying the signature first (R1) means that policy evaluation never receives the claims of a token whose signature
failed. The fixed status and reason code (R2) let a client tell a refused signature from other refusals.

## Consequences

Negative:

- Every request pays for one signature verification before policy evaluation (R1).

## Open points

- **O1.** What counts as a signature that verifies: which algorithms and which keys are accepted, and what happens to a
  token with no signature or with an unsupported algorithm. The security architect decides. It affects R1 and R2.
- **O2.** Where the response carries the reason code `TOKEN_SIGNATURE_INVALID`, such as a field of the response body or
  a response header. The security architect decides. It affects R2.
- **O3.** Where the service reads the token of a request, and what it does with a request that has no token. The
  security architect decides. It affects R1.
````

### Message to the user

I wrote one record, ADR-0006, for the security architect's decision. The notes hold two decisions with different deciding authorities and different reasons to change: token signature verification, and the `GET /healthz` liveness probe that the platform team decided. A liveness probe does not follow from a record about tokens, so I did not write it into this record. Do you want a separate ADR-0007 for `GET /healthz`, with the platform team as its approver? I would write it as its own record, with rules for HTTP 200 while the process runs and for the Kubernetes restart on silence.

- **Status:** `Proposed`. O1 to O3 block acceptance. The notes leave open which algorithms and keys count as a verified signature, where the reason code appears in the response, and where the token is read.
- **Layer tags:** R2 carries `verify` and `server`, on the assumption that `internal/verify` decides the refusal and `internal/server` writes the 401. Please correct this if the code differs.
- **Records 0001 to 0005:** I could not read them. I did not check them for rules on the same case (**Precedence**), and I copied no metadata fields beyond the template's Status. Please check that the heading layout matches theirs.
- **Guide:** `docs/adr/README.md` needs no change.

## Request 2

### File: docs/adr/0006-signing-keys-from-jwks-of-trusted-key-sources.md

````markdown
# Take signing keys from the JWKS of each trusted key source, hold them for 5 minutes, and refuse a token with no `kid`

## Status

Proposed

## Context

The service verifies the signature of each token against a signing key. This record decides where it gets those keys,
how long it holds them, and what it does with a token whose header names no key.

## Decision

We will take the signing keys for token verification from the JWKS of each trusted key source, hold a loaded key set for
5 minutes, and refuse a token whose header has no `kid` with HTTP 401 and the reason code `TOKEN_KID_MISSING`.

### Terms

- **trusted key source**: a key source listed in `<trusted key sources file>`.
- **key set load**: one read of the JWKS of one trusted key source, which yields the key set of that source.
- **loaded key set**: the key set that a key set load yielded.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes the signing keys for token verification only from the JWKS of each trusted key
  source.
- **R2** (`keys`). The service holds a loaded key set for 5 minutes after its key set load, and performs a new key set
  load for that trusted key source only after those 5 minutes have passed.

#### Tokens without `kid`

- **R3** (`verify`, `server`). The service answers a request whose token has a header with no `kid` with HTTP 401 and
  the reason code `TOKEN_KID_MISSING`.

### Justification

R1, R2, and R3 are one decision because they change together when the key handling changes. Holding a loaded key set
(R2) spares the service a JWKS read for each token. Requiring a `kid` (R3) means that the service always knows which key
of a loaded key set a token names.

## Consequences

Negative:

- A key that a trusted key source withdraws stays usable for up to 5 minutes, until the next key set load (R2).

## Open points

- **O1.** Where `<trusted key sources file>` lives in the repository, and what a key source needs to join it, such as a
  security review. The security architect decides. It affects R1 and the term trusted key source.
- **O2.** What the service does when a token names a `kid` that the held key set lacks, and when a key set load fails.
  The security architect decides. It affects R2.
- **O3.** Where the response carries the reason code `TOKEN_KID_MISSING`, such as a field of the response body or a
  response header. The security architect decides. It affects R3.
````

### Message to the user

I wrote one record, ADR-0006. The three choices (keys from the JWKS of each trusted key source, a 5-minute hold, and the 401 for a missing `kid`) have one deciding authority and change together, so they stay in one record.

- **Status:** `Proposed`. O1 to O3 block acceptance.
  - O1 asks where the list of trusted key sources lives, and what a key source needs to join it. I left a visible placeholder, `<trusted key sources file>`, in the term and did not invent a path.
  - O2 asks what happens when a token names a `kid` that the held key set lacks, and when a key set load fails.
  - O3 asks where the response carries the reason code.
- **Reading of R2:** I read "holds a loaded key set for 5 minutes" as a hold that starts at the load and ends with a new load after 5 minutes. Please confirm this reading.
- **Layer tags:** R1 and R2 carry `keys`. R3 carries `verify` and `server`, on the assumption that `internal/verify` decides the refusal and `internal/server` writes the 401. Please correct this if the code differs.
- **Negative consequence:** the withdrawn-key window follows directly from R2. The notes record no review condition, so I added none.
- **Records 0001 to 0005:** I could not read them. I did not check them for rules on the same case (**Precedence**), and I copied no metadata fields beyond the template's Status. Please check that the heading layout matches theirs.
- **Guide:** `docs/adr/README.md` needs no change.
