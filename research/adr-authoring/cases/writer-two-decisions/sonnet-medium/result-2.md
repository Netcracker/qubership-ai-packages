## Request 1

### File: docs/adr/0006-verify-token-signature-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation and refuse an invalid one with HTTP 401

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. Policy evaluation reads the claims of that token.

## Decision

We will verify the signature of every token before policy evaluation, and we will refuse a token whose signature does
not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of every token that a request carries before it evaluates
  policy for that request.
- **R2** (`verify`, `server`). The service refuses a token whose signature does not verify with HTTP 401 and the reason
  code `TOKEN_SIGNATURE_INVALID`.

### Justification

Policy evaluation reads claims that an unverified signature does not vouch for, so verification comes first (R1). A
fixed reason code lets a caller tell a signature failure from other refusals (R2).

## Consequences

Negative:

- Every request that carries a token pays for a signature verification before policy evaluation (R1). The notes record
  no measured cost.

## Open points

- **O1.** Where the response carries the reason code in R2, such as a field of the response body or a response header.
  The security architect decides, unless an existing record already settles the response format. It affects R2.
````

### Message to the user

I wrote ADR 0006 for the signature decision only. The notes hold two decisions: the security architect's signature verification and the platform team's `GET /healthz` liveness probe. They have different authorities and different reasons to change, so they belong in two records. I did not write the second one. Do you want a separate ADR for `GET /healthz`? It would likely be tagged `server`.

- **Status:** `Proposed`. It stays that way until O1 is answered and the team signs off.
- **Metadata:** I left out Owner and Participants and approvers. If records 0001 to 0005 carry those fields, tell me who the owner and approvers are.
- **Layer tags:** R2 carries `verify` and `server`, because I assumed `verify` produces the reason code and `server` produces the status. I couldn't read the code, so please correct the tags if that is wrong.
- **Reasons:** the notes give no reasons and no rejected alternatives. The Justification is my inference from what the rules do. Tell me the team's actual reasons and any alternatives they rejected, and I'll replace it.
- **Related records:** I couldn't read records 0001 to 0005. Please check them for rules on the same 401 case, or on the response format. If one exists, R2 needs a precedence statement.
- **Confirmation:** no test exists yet, so I left that section out.

## Request 2

### File: docs/adr/0006-take-signing-keys-from-trusted-jwks-and-require-kid.md

````markdown
# Take signing keys from the JWKS of each trusted key source, hold them for 5 minutes, and require `kid`

## Status

Proposed

## Context

token-gate verifies the signature of each token it checks before policy evaluation. Verification needs the signing keys
of the party that issued the token.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold a loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **key source**: a service that publishes a JWKS.
- **trusted key source**: a key source listed in `<trusted key sources file>`. O1 asks for the file and for what
  qualifies a key source to be listed.
- **loaded key set**: the keys that the service parsed from one load of the JWKS of one trusted key source.

### Rules

#### Source of keys

- **R1** (`keys`). The service takes its signing keys from the JWKS of each trusted key source, and from no other
  source.

#### Holding keys

- **R2** (`keys`). The service discards a loaded key set 5 minutes after it loaded that key set, and loads the key set
  again from its trusted key source before it verifies a later token with a key of that source.

#### Token header

- **R3** (`verify`, `server`). The service refuses a token whose header has no `kid` member with HTTP 401 and the
  reason code `TOKEN_KID_MISSING`.

### Justification

The three rules sit in one record because they change together when the key handling changes (R1, R2, R3).

## Consequences

Negative:

- A key that a trusted key source removes from its JWKS stays usable for up to 5 minutes, until the service discards
  the loaded key set that holds it (R2). The notes record no review condition. As a proposal, review R2 if the team
  needs faster revocation.

## Open points

- **O1.** Where the list of trusted key sources lives, and what a key source needs to be listed, such as a security
  review. The security architect decides. It affects R1 and the term trusted key source. If the list sits in one file,
  a rule that requires a `CODEOWNERS` entry for that file may replace the criterion.
- **O2.** Whether the service may load a key set before the 5 minutes pass, for example when a token names a `kid`
  that the held key set lacks. The answers are "never before 5 minutes" and "once for an unknown `kid`". The security
  architect decides. It affects R2.
- **O3.** What the service does with a token whose key source cannot be reloaded after the 5 minutes pass. The answers
  are "refuse the token" and "keep using the discarded key set". The security architect decides. It affects R2.
- **O4.** Where the response carries the reason code in R3, such as a field of the response body or a response header.
  The security architect decides, unless an existing record already settles the response format. It affects R3.
````

### Message to the user

I wrote this as one record. The three choices come from one authority and change together, which makes them one decision.

- **Status:** `Proposed`. O1 to O4 block acceptance.
- **Placeholder:** `<trusted key sources file>` in the Terms is a placeholder, because the notes don't say which key sources are trusted or where the list lives. Where is the list, and what qualifies a key source to be on it?
- **Scope:** R1 says "and from no other source". The notes don't say that explicitly. I added it so a checker can fail a key taken from elsewhere. Remove it if the team means something else.
- **R2 questions:** the notes don't say whether the service may reload early or what happens when a reload fails. O2 and O3 ask. Please answer them, or tell me the team's choice.
- **Metadata:** I left out Owner and Participants and approvers. If records 0001 to 0005 carry those fields, tell me who the owner and approvers are.
- **Layer tags:** R3 carries `verify` and `server`, on the assumption that `verify` produces the reason code and `server` produces the status. I couldn't read the code, so please correct the tags if that is wrong.
- **Reasons:** the notes record no rejected alternatives, so there is no Alternatives considered section. Tell me any the team weighed, and I'll add them.
- **Related records:** I couldn't read records 0001 to 0005. Please check them for rules on keys, caching, or the 401 response. If one exists, this record needs a precedence statement.
- **Confirmation:** no test exists yet, so I left that section out.
