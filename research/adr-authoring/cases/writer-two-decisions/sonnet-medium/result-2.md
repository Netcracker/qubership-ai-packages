## Request 1

### File: docs/adr/0006-verify-token-signatures-before-policy-evaluation.md

````markdown
# Verify the signature of every token before policy evaluation

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation.

## Decision

We will verify the signature of every token before policy evaluation, and refuse a token whose signature does not
verify.

### Rules

#### Signature verification

- **R1** (`verify`). The service verifies the signature of the token of each request before policy evaluation. It
  refuses a token whose signature does not verify with HTTP 401 and the reason code `TOKEN_SIGNATURE_INVALID`.

## Open points

- **O1.** Which signing keys and algorithms count when the service verifies a signature? This record assumes that they
  are settled outside it. The answers under consideration are that an existing record already settles them, or that this
  record needs a rule for them. The security architect decides. Affects R1.
````

### Message to the user

I wrote ADR-0006 for the signature decision only.

**The health check needs its own record.** The platform team settled `GET /healthz`, not the security architect, and it changes for a different reason. A reader would not look for a liveness probe under a title about token signatures. I propose this as ADR-0007, and can write it if you agree:

- **Title:** Answer `GET /healthz` with HTTP 200 while the process runs
- **Rule, layer `server`:** the service answers `GET /healthz` with HTTP 200 while its process runs.
- **Reason:** Kubernetes can restart the service when it stops answering.

**ADR-0006 stays `Proposed` until ADR-0006 O1 is answered.** Which keys and algorithms does the security architect accept, and does one of the existing records already say so? Once that is settled and the decision is signed off, the status can become `Accepted`.

**Please also check:**

- I could not read records 0001 to 0005, so I have not checked them for overlapping or conflicting rules, and ADR-0006 links none of them.
- I tagged ADR-0006 R1 as `verify` without seeing the code. If `internal/server` produces the 401 response, the rule should carry `server` too.
- The notes mention no other options, so the record has no **Alternatives considered** section. Did the security architect weigh any?

## Request 2

### File: docs/adr/0006-load-signing-keys-from-jwks-and-require-kid.md

````markdown
# Load signing keys from JWKS, hold them for 5 minutes, and require a `kid` in each token

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation. Token verification needs the signing keys of the
key sources that the service trusts.

## Decision

We will take signing keys from the JWKS of each trusted key source, hold each loaded key set for 5 minutes, and refuse a
token whose header has no `kid`.

### Terms

- **trusted key source**: a key source that the service's configuration lists as trusted.
- **key set**: the signing keys that the service loads from the JWKS of one trusted key source.

### Rules

#### Signing keys

- **R1** (`keys`). The service takes signing keys from the JWKS of each trusted key source.
- **R2** (`keys`). The service holds a loaded key set for 5 minutes.

#### Token header

- **R3** (`verify`). The service refuses a token whose header has no `kid` with HTTP 401 and the reason code
  `TOKEN_KID_MISSING`.

## Open points

- **O1.** How is a key source trusted? This record assumes that the service's configuration lists the trusted key
  sources. The answers under consideration are a list in the configuration, or a fixed set that a rule of this record
  names. The security architect decides. Affects R1.
- **O2.** May the service reload a key set before 5 minutes pass, for example when a token's `kid` is not in the set?
  The answers under consideration are yes and no. The security architect decides. Affects R2.
- **O3.** What does the service do when 5 minutes have passed and the reload fails? The answers under consideration are
  that it stops using the old key set, or that it keeps using it until a reload succeeds. The security architect
  decides. Affects R2.
````

### Message to the user

I wrote all three choices into one record, ADR-0006. The security architect settled them, and they change together when the key handling changes.

**It stays `Proposed` until these questions for the security architect are answered:**

1. **Trusted key sources (ADR-0006 O1):** is a list in the service's configuration correct? I assumed it.
2. **Early reload (ADR-0006 O2):** may the service reload before 5 minutes pass? Allowing it picks up rotated keys sooner. If so, you may want a limit, so that tokens with made-up `kid` values cannot force constant reloads.
3. **Failed reload (ADR-0006 O3):** should the old key set stay in use? Keeping it rides out an outage of the key source, but a revoked key stays accepted for longer.

**Please also check:**

- The notes do not say whether JWKS is the *only* allowed source of signing keys, so ADR-0006 R1 does not forbid others. Should it?
- No rule covers a token whose `kid` matches no loaded key. If the security architect has decided the response and reason code for that case, it should be added.
- I could not read records 0001 to 0005, so I have not checked them for overlapping or conflicting rules, and ADR-0006 links none of them.
- The notes mention no other options, so the record has no **Alternatives considered** section. Were any weighed?
