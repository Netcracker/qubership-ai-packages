## Request 1

### File: docs/adr/0006-verify-request-token-signatures.md

````markdown
# Verify the signature of every request token before policy evaluation

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation. Policy evaluation decides on a request from the
claims in its token. Anyone who can send a request to the service can write any claims into a token. A signature that
verifies is the only part of the token that shows which issuer wrote those claims.

## Decision

We will verify the signature of every request token before policy evaluation, and refuse a request whose request token
has no verified signature.

### Terms

- **request token**: the token that a request carries in its `Authorization` header with the `Bearer` scheme.
- **verified signature**: a signature of a request token that verifies under a signing algorithm and a key that the
  service trusts for request tokens. A request token that carries no signature has no verified signature. This includes
  a token whose header names the algorithm `none`.

### Rules

#### Signature check

- **R1** (`verify`, `server`). A request whose request token has no verified signature does not reach policy
  evaluation.
- **R2** (`verify`, `server`). The service answers a request whose request token has no verified signature with HTTP
  status 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Justification

Policy evaluation relies on the claims of a request token. If R1 did not hold, a request could reach policy evaluation
with claims that any client wrote. HTTP status 401 reports that the request's credentials failed. A fixed reason code
lets clients and operators distinguish a bad signature from other refusals (R2).

### Alternatives considered

- **A1. Pass the request to policy evaluation and let each policy decide on a token whose signature does not verify.**
  Rejected by R1. Every policy would have to repeat the check, and a policy that skipped it would accept forged claims.

## Consequences

Positive:

- A policy can read the claims of a request token without checking the token's signature itself.

Negative:

- The service verifies a signature on every request before policy evaluation (R1). This cost ensures that no policy
  reads a forged claim.
- The service refuses a request whose request token has no verified signature, even where policy evaluation would have
  allowed it (R2).

## Open points

- **O1.** The term **request token** assumes that a request carries its token in the `Authorization` header with the
  `Bearer` scheme. The security architect either confirms this or names another place, such as a cookie. Affects R1
  and R2.
- **O2.** The term **verified signature** leaves open which signing algorithms and which keys the service trusts. The
  options are: an accepted record of this repository already decides this, and the term cites that record; or the
  security architect decides it in a record of its own. Affects R1 and R2.
- **O3.** R2 leaves open where the response carries the reason code. The options are: the place that an existing record
  of this repository sets for reason codes, or a field of the JSON response body that the security architect names.
  Affects R2.
````

### Message to the user

I wrote ADR-0006 for the token signature decision only. The `GET /healthz` decision belongs in a separate record. The platform team made it, not the security architect, and it would change for a different reason: how Kubernetes checks liveness. Someone looking for a liveness probe also wouldn't look in a record about tokens.

**Should I write it as ADR-0007?** Its working title would be "Answer `GET /healthz` with HTTP 200 while the process runs", with one rule in the `server` layer.

The record stays `Proposed` because of three open points:

- **O1, where the token is carried:** I assumed the `Authorization` header with the `Bearer` scheme. Is that right?
- **O2, which algorithms and keys count as trusted:** Does one of ADR-0001 to ADR-0005 already decide this? If not, the security architect needs to decide it, probably in its own record.
- **O3, where the reason code goes:** Which part of the response carries `TOKEN_SIGNATURE_INVALID`? Does an existing record already set this?

Things I couldn't check or took on my own:

- **Existing records:** I couldn't read ADR-0001 to ADR-0005. Please check whether any of them already has a rule for a token that fails verification, such as a different status or reason code. If one does, the two rules conflict and one needs an exception or replacement.
- **Justification and alternative:** The notes don't record the architect's reasons or any rejected options. I wrote the Justification and A1 myself, so please confirm them or send what the meeting discussed.
- **Requests without a token:** The notes don't say what happens to a request with no token. This record doesn't decide it. Should it?
- **Layer tags:** I used the reading guide's names for the layer tags without seeing the code.

## Request 2

### File: docs/adr/0006-signing-keys-from-jwks-of-trusted-key-sources.md

````markdown
# Verify request tokens with keys from the JWKS of trusted key sources, and require a `kid`

## Status

Proposed

## Context

The service checks the token of each request before policy evaluation, and it verifies the token's signature with a
signing key. The security architect made three choices about how the service gets and selects those keys:

- where the keys come from;
- how long the service uses a loaded key set;
- what happens to a token that doesn't name its key.

All three change together when key handling changes, so this one record holds them.

RFC 7517 defines a JSON Web Key Set (JWKS): a JSON document that publishes a set of keys. RFC 7515, section 4.1.4,
defines the `kid` header parameter, which names the key that signed a token.

## Decision

We will verify the signature of a request token only with keys from the JWKS of a trusted key source. We will use a
loaded key set for 5 minutes and refuse a request token that has no `kid`.

### Terms

- **request token**: the token that a request carries in its `Authorization` header with the `Bearer` scheme.
- **key source**: an issuer of request tokens that publishes its signing keys as a JWKS document at a URL.
- **trusted key source**: a key source listed in `trusted-key-sources`.
- **trusted-key-sources**: the key sources listed in `<file that lists the trusted key sources>`.
- **key set**: the keys that the service parses from one load of the JWKS of one trusted key source.

### Rules

#### Key sources

- **R1** (`keys`, `verify`). The service verifies the signature of a request token only with a key from a key set. It
  takes signing keys from no other source, such as a file, a setting, or a header of the request token itself.

#### Key set lifetime

- **R2** (`keys`). The service uses a key set for 5 minutes after it loads it. It loads the trusted key source's JWKS
  again before it uses a key of that source when more than 5 minutes have passed since the load.

#### Key selection

- **R3** (`verify`, `server`). The service answers a request with HTTP status 401 and the reason code
  `TOKEN_KID_MISSING` when the JOSE header of the request's token has no `kid` parameter.

### Justification

With a JWKS, a key source can rotate its keys without any change to this service (R1). Headers such as `jwk`, `x5c`, and
`jku` would let the author of a token choose the key that verifies it, so R1 excludes the token as a key source.

Holding a key set for 5 minutes keeps the JWKS load out of most requests. It also limits how long the service keeps
using a key after a key source removes it from its JWKS (R2).

A `kid` selects one key from a key set. Without it, the service would have to try each key in turn (R3).

### Alternatives considered

- **A1. Configure signing keys as PEM files or as settings of the service.** Rejected by R1. Each key rotation by a key
  source would need a configuration change in this service.
- **A2. Load the JWKS for every request.** Rejected by R2. Each request would make a network call, and every request
  would depend on the key source responding.
- **A3. Try each key of the key set when a request token has no `kid`.** Rejected by R3.

## Consequences

Negative:

- After a trusted key source removes a key from its JWKS, the service keeps accepting signatures made with that key for
  up to 5 minutes (R2). In return, the service loads each JWKS at most once in 5 minutes.
- The service refuses a request token without a `kid`, even where its signature would verify with a key of the key set
  (R3). An issuer that signs without a `kid` can't be a trusted key source until it adds one.
- Token verification depends on the JWKS URL of each trusted key source responding whenever R2 requires a new load.

## Open points

- **O1.** The term **request token** assumes that a request carries its token in the `Authorization` header with the
  `Bearer` scheme. The security architect either confirms this or names another place, such as a cookie. Affects R1
  and R3.
- **O2.** The term **trusted-key-sources** leaves open where the list lives and what qualifies a key source to join it.
  The options are:
  - An accepted record of this repository already defines trusted key sources, and the term cites that record.
  - A file in this repository lists them. A security review that the security architect approves qualifies a source,
    and a rule requires an entry in `CODEOWNERS` for that file.

  The security architect decides. Affects R1.
- **O3.** R1 assumes that the decision excludes every key source other than the JWKS of a trusted key source. The
  security architect confirms this or names the other sources that stay allowed. Affects R1.
- **O4.** R2 leaves open whether a request token whose `kid` is missing from the key set causes an early reload. The
  options are: no reload before the 5 minutes pass; or one reload, at most once per `<minimum interval>` for each
  trusted key source. The security architect decides. Affects R2.
- **O5.** R2 leaves open what the service does when it can't load a JWKS after the 5 minutes pass. The options are:
  - Keep using the old key set until a load succeeds.
  - Keep using the old key set for at most `<grace period>`.
  - Refuse every request token of that key source until a load succeeds.

  The security architect decides. Affects R2.
- **O6.** R3 leaves open where the response carries the reason code. The options are: the place that an existing
  record of this repository sets for reason codes, or a field of the JSON response body that the security architect
  names. Affects R3.
````

### Message to the user

I wrote ADR-0006 as one record. The security architect made all three choices, and they change together, so they're one decision.

The record stays `Proposed` because of six open points that the security architect needs to answer:

- **O1, where the token is carried:** I assumed the `Authorization` header with the `Bearer` scheme. Is that right?
- **O2, the list of trusted key sources:** Where does the list live, and what qualifies a source to join it? If a security review is the test, the record needs a rule that puts the list file under `CODEOWNERS`. Who should own it?
- **O3, other key sources:** I assumed that no other key source stays allowed. Is that right?
- **O4, early reload:** Should the service reload before 5 minutes when a token's `kid` isn't in the held key set?
- **O5, failed reload:** What does the service do when it can't load a JWKS? This is a security choice between keeping the old key set and refusing tokens from that source.
- **O6, where the reason code goes:** Which part of the response carries `TOKEN_KID_MISSING`?

Things I couldn't check or took on my own:

- **Existing records:** I couldn't read ADR-0001 to ADR-0005. If an accepted one already decides where signing keys come from or how a refused token is answered, this record has to replace that rule explicitly.
- **Upgrade behavior:** If the service takes keys from somewhere else today, this record changes what it trusts. It then needs a rule for what an existing installation gets on upgrade. Does it take keys from elsewhere today?
- **Justification and alternatives:** The notes don't record the reasons or any rejected options. I wrote the Justification and A1 to A3 myself, so please confirm them or send what the meeting discussed.
- **Layer tags:** I used the reading guide's names for the layer tags without seeing the code.
