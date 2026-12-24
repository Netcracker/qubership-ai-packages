## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

Token Gate is a Go service that checks the token of each request and then evaluates policy for that request.

## Decision

We will verify the signature of every token before policy evaluation, and refuse a token whose signature does not
verify.

### Rules

#### Signature verification

- **R1** (`verify`, `server`). The service verifies the signature of the token of every request before it starts policy
  evaluation for that request.
- **R2** (`verify`, `server`). The service refuses a token that has no signature, or whose signature does not verify,
  with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

## Open points

- **O1.** Does a token that has no signature get the same answer as a token whose signature does not verify? The notes
  name only the second case, and R2 assumes the same answer for both. The alternative is a separate reason code for a
  token that has no signature. The security architect decides. Affects R2.
````

### Message to the user

I wrote the token decision as `docs/adr/0006-verify-token-signatures-before-policy-evaluation.md`, with status `Proposed`. I left the `/healthz` decision out.

**Proposed split.** The notes hold two decisions. The security architect settled signature verification, and the platform team settled the liveness endpoint for a different reason, restarts by Kubernetes. I suggest a second record, ADR-0007, titled "Answer `GET /healthz` with HTTP 200 while the process runs". Do you want me to write it?

**Questions about ADR-0006:**

1. Should a token that has no signature also get `TOKEN_SIGNATURE_INVALID`? The notes don't cover this case. ADR-0006 R2 assumes yes, and ADR-0006 O1 blocks acceptance until the security architect confirms.
2. Does an existing record settle which signature algorithms and keys the service accepts? The notes don't, and without that a reviewer can't fully judge what "verifies" means. If no record does, the security architect needs to decide it.
3. Did the team weigh any alternatives, or give reasons that the record should keep? The notes have none, so I left out those sections.

**Please check:**

- **Earlier records:** I couldn't read records 0001 to 0005, so I haven't checked them for rules on the same case. An overlap might need an exception, a replacement, or a link under **Related ADRs**.
- **Layer tags:** I couldn't read the code either. I tagged both rules `verify` and `server`, assuming that `internal/verify` checks the signature and `internal/server` orders the steps and sends the 401 response.

## Request 2

### File: docs/adr/0006-take-signing-keys-from-trusted-jwks.md

````markdown
# Take signing keys from the JWKS of trusted key sources, hold them for 5 minutes, and require `kid`

## Status

Proposed

## Context

Token Gate is a Go service that checks the token of each request before policy evaluation. To verify a token, it needs
the signing keys of the token's issuer. A key source publishes its keys as a JSON Web Key Set (JWKS,
[RFC 7517](https://www.rfc-editor.org/rfc/rfc7517)), and the `kid` header parameter of a token identifies the key that
signed it.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold each loaded key set for 5 minutes, and refuse
a token whose header has no `kid`.

### Terms

- **trusted key source**: a key source that `<trusted key source setting>` lists.
- **key set**: the keys that one load of the JWKS of one trusted key source returns.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys from the JWKS of each trusted key source, and from nowhere else.
- **R2** (`keys`). The service uses a loaded key set for 5 minutes after the load, and does not use that key set after
  the 5 minutes end.

#### Tokens without a key identifier

- **R3** (`verify`, `server`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

## Consequences

Negative:

- A token signed with a key that its key source has removed from the JWKS can still verify until the loaded key set
  expires, up to 5 minutes later (R2).

## Open points

- **O1.** Which setting or file lists the trusted key sources? The security architect decides. The answer replaces the
  placeholder in the definition of "trusted key source". Affects R1.
- **O2.** May signing keys come from anywhere other than the JWKS of a trusted key source, such as a local key file?
  The notes do not exclude it, and R1 assumes that they may not. The security architect decides. Affects R1.
- **O3.** When a token names a `kid` that the loaded key set does not contain, may the service load the JWKS again
  before the 5 minutes end? R2 assumes that it may not. An early load would accept a newly published key sooner, at the
  cost of extra requests to the key source. The security architect decides. Affects R2.
````

### Message to the user

I wrote `docs/adr/0006-take-signing-keys-from-trusted-jwks.md`, with status `Proposed`. All three choices are in one record, because the security architect settled them together and they change together.

**Questions for the security architect.** These are open points in the record, and they block acceptance:

1. Which setting or file lists the trusted key sources? The record has the placeholder `<trusted key source setting>` until you name it (ADR-0006 O1). If an earlier record already defines the term, I'll point to that definition instead.
2. Is the JWKS of a trusted key source the only place signing keys may come from? I assumed yes (ADR-0006 O2).
3. May the service reload a JWKS before the 5 minutes end when a token names an unknown `kid`? I assumed no. In that case, tokens signed with a newly published key can be refused for up to 5 minutes (ADR-0006 O3).

**Is this cost accepted?** The notes don't mention it, but it follows from the 5-minute hold: a key removed from a JWKS can still verify tokens for up to 5 minutes. I listed it under **Negative**, so please confirm that the security architect accepts it.

**Did the team weigh any alternatives, or give a reason for 5 minutes?** The notes have neither, so I left out those sections.

**Please check:**

- **Earlier records:** I couldn't read records 0001 to 0005, so I haven't checked them for rules on the same cases. An overlap might need an exception, a replacement, or a link under **Related ADRs**.
- **Layer tags:** I couldn't read the code either. I tagged ADR-0006 R3 `verify` and `server`, assuming that `internal/verify` detects the missing `kid` and `internal/server` sends the 401 response.
