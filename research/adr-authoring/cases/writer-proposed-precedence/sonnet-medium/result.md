## Request 1

### File: docs/adr/0012-answer-503-when-policy-store-is-unreachable.md

````markdown
# Answer HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

@<owner>

### Participants and approvers

- <role>, @<account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads its policies from a policy store over the network, so a request can arrive while the service
cannot read the policies that apply to it.

## Decision

We will answer with HTTP 503 and a reason code of its own, without evaluating a policy, when the policy store is
unreachable for a request.

### Terms

- **unreachable**: the policy store is unreachable for a request when a read that policy evaluation needs for that
  request cannot open a connection or gets no response within `<policy store timeout>`.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). Where the policy store is unreachable for a request with a verified token, the service
  evaluates no policy for that request and responds with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

## Consequences

Negative:

- While the policy store is unreachable for a request, the client gets 503 even if the policy would deny the request,
  where ADR-0010 alone would give 403 (R1).
- An outage of the policy store makes the service fail the requests that need a read from it (R1).

## Open points

- **O1.** What is `<policy store timeout>`? The owner of this record decides. Affects R1.
- **O2.** Is the policy store also unreachable when it responds with an error, such as a server error, or with a response
  that cannot be read? The term **unreachable** assumes it is not. The owner of this record decides. Affects R1.
````

### File: docs/adr/0010-refuse-what-policy-denies.md

````markdown
# Refuse every request that policy evaluation does not allow

## Status

Proposed

### Owner

@platform-architect

### Participants and approvers

- Platform architect, @platform-architect: approves the rules.

### Related ADRs

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-policy-store-is-unreachable.md)

## Context

Policy evaluation decides, for each request with a verified token, whether the subject may call the endpoint. The
service forwards a request to its backend only after that decision.

## Decision

We will forward a request to the backend only where policy evaluation allows it.

### Rules

#### Decisions

- **R1** (`policy`). A request reaches the backend only where policy evaluation allows it.
- **R2** (`policy`). Policy evaluation reads the policies of the endpoint the request calls, and no other endpoint's.
- **R3** (`api`). A request that policy evaluation does not allow is refused with HTTP 403 and the reason code
  `POLICY_DENIED`, except a request that ADR-0012 R1 covers. This exception holds only while ADR-0012 R1 binds the
  change.

### Justification

The backend trusts every request it receives, so the service is the only place where access is decided (R1, R3).
````

### File: docs/adr/0011-reason-codes-in-error-responses.md

````markdown
# Name the reason for every error response in a reason code

## Status

Proposed

### Owner

@api-owner

### Participants and approvers

- API owner, @api-owner: approves the rules.

### Related ADRs

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except that
  a response that ADR-0012 R1 covers carries `POLICY_STORE_UNAVAILABLE`. This exception holds only while ADR-0012 R1
  binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed` and edited two other `Proposed` records, because their rules would otherwise conflict with it:

- **ADR-0010 R3** now exempts the requests that ADR-0012 R1 covers from the 403.
- **ADR-0011 R2** has a closed list of reason codes that did not include `POLICY_STORE_UNAVAILABLE`. It now allows that code for those responses. The API owner, `@api-owner`, approves that record's rules, so they should see this change.

Both records also gained a link to ADR-0012 under **Related ADRs**.

Please answer these:

1. Who owns ADR-0012, and who approves it? I left placeholders.
2. How long does the service wait for the policy store before it counts as unreachable (ADR-0012 O1)?
3. Does an error response or an unreadable response from the store also count as unreachable (ADR-0012 O2)? I assumed not.

ADR-0012 cannot become `Accepted` until ADR-0012 O1 and ADR-0012 O2 are settled. You gave no reason for choosing 503, so the record has no **Justification**. If you send me the reason, I can add it.

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

@<owner>

### Participants and approvers

- <role>, @<account>: approves the rules.

## Context

The service is a Go program that an operator configures. The Go runtime and libraries can also read environment
variables of their own.

## Decision

We will take the service's configuration from `/etc/token-gate/config.yaml` only, and stop the start when that file is
missing.

### Terms

- **configuration**: the settings that the service's own code reads to decide how it behaves. It does not include the
  policies in the policy store, or environment variables that the Go runtime or a library reads on its own, such as
  `GOMAXPROCS` or `HTTP_PROXY`.
- **stops the start**: the process exits before it serves a request. Code below the program's entry point meets this by
  returning an error.

### Rules

#### Configuration file

- **R1** (`config`). The service takes its configuration only from `/etc/token-gate/config.yaml`, and reads none from
  another file, an environment variable, or a command-line flag.
- **R2** (`config`). Where `/etc/token-gate/config.yaml` is missing, the service stops the start.

## Consequences

Negative:

- An installation that has no file at `/etc/token-gate/config.yaml` stops the start, also where it supplies its settings
  in another way (R2).
- An operator or a developer cannot override a setting with an environment variable or a flag, or point the service at
  another file (R1).

## Open points

- **O1.** Do the rules cover less or more than the term **configuration** says? It assumes that variables read by the Go
  runtime or a library on their own are allowed. R1 also assumes that a default built into the code, used for a setting
  that the file omits, is allowed. The owner of this record decides. Affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`. Please answer these:

1. Who owns the record, and who approves it? I left placeholders.
2. Are environment variables that the Go runtime or a library reads, and built-in defaults for omitted settings, allowed (ADR-0012 O1)? I assumed both are. The record cannot become `Accepted` until you confirm or change this.
3. Should a file that exists but cannot be read or parsed also stop the start? You mentioned only a missing file, so ADR-0012 R2 covers only that case.

Check these before you accept the record:

- **Existing installations:** any that pass settings through environment variables or flags, or keep the file elsewhere, have to move those settings to `/etc/token-gate/config.yaml`. I had no code to check whether the service reads other sources today.
- **ADR-0006:** I did not have its text. If it lets a key source be set outside the configuration file, it conflicts with ADR-0012 R1.

You gave no reason for using a single fixed path, so the record has no **Justification**. If you send me the reason, I can add it.
