## Request 1

### File: docs/adr/0012-refuse-with-503-when-policy-store-is-unreachable.md

````markdown
# Refuse a request with HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

`@<owner account>`

### Participants and approvers

- `<role>`, `@<approver account>`: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)

## Context

Policy evaluation reads its policies from a policy store over the network, so the store can be unreachable when a
request needs a decision.

## Decision

We will refuse a request with HTTP 503 and a reason code of its own when the policy store is unreachable, instead of
evaluating the policy.

### Terms

- **unreachable**: the policy store is unreachable for a request when a read of the policies for that request gets no
  complete response, because the connection cannot be opened, the connection breaks, or the read times out. A store that
  returns an error response is not unreachable.

### Rules

#### Policy store failures

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate the policy
  for that request and refuses the request with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

The refusal of ADR-0010 R3 reports a policy decision. When the store is unreachable, no decision exists, and a separate
status and reason code let the client distinguish an outage from a denial (R1).

## Open points

- **O1.** Does a policy store that returns an error response, such as HTTP 500, count as unreachable? The definition
  assumes that it does not. The alternative is to count it, so that R1 covers that case too. The owner of this record
  decides. Affects R1.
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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`, except where the policy store is unreachable, a case that ADR-0012 R1 decides. The exception holds
  only while ADR-0012 R1 binds the change.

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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list, apart from the exception in R2.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in a
  response to a request that ADR-0012 R1 refuses, which carries the reason code that ADR-0012 R1 sets. The exception
  holds only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 holds the 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

I also edited two `Proposed` records that contradicted it:

- **ADR-0010 R3** required the 403 for every request that policy evaluation does not allow. It now has an exception for an unreachable policy store, so the 503 wins there.
- **ADR-0011 R2** has a closed list of reason codes that does not include `POLICY_STORE_UNAVAILABLE`. It now has an exception for the response of ADR-0012 R1, and I adjusted the record's Decision sentence to match.

Both exceptions hold only while ADR-0012 R1 binds a change, which under your guide means once ADR-0012 is accepted. @platform-architect and @api-owner should review the edits to their records.

Questions for you:

1. Who owns ADR-0012, and who approves it? The record has placeholders for both.
2. Does a policy store that responds with an error, such as HTTP 500, count as unreachable? I assumed that it does not, so ADR-0010 R3 still decides that case. ADR-0012 O1 records the question and blocks acceptance until it is answered.

I defined "unreachable" as a failed connection, a broken connection, or a read that times out. The record sets no timeout value, so that is left to the implementation. If you want a fixed value, tell me the number and I will add it as a rule.

## Request 2

### File: docs/adr/0012-read-configuration-only-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

`@<owner account>`

### Participants and approvers

- `<role>`, `@<approver account>`: approves the rules.

## Decision

We will read the configuration of the service only from `/etc/token-gate/config.yaml`, and stop the start when that file
is missing.

### Terms

- **configuration**: every setting whose value an operator chooses for an installation and the code of the service reads,
  such as the address of the policy store. Data that the service fetches from a configured source, such as a policy from
  the policy store, is not configuration.
- **stops the start**: the process exits before it serves a request. A package below the entry point meets a rule with
  this outcome by returning an error that makes the entry point exit.

### Rules

#### Configuration source

- **R1** (`verify`, `policy`, `api`, `config`). The service reads its configuration from `/etc/token-gate/config.yaml`
  and from no other source. A setting given anywhere else, such as in an environment variable, a command-line flag, or
  another file, has no effect.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

### Justification

The file is the only source of configuration, so a service that started without it would run with none of the settings
its operator chose (R1, R2).

## Consequences

Negative:

- An installation that does not have the file when it upgrades to a version with this behavior stops the start (R2). The
  operator has to create the file before the upgrade.
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 makes `/etc/token-gate/config.yaml` the only source of configuration, and ADR-0012 R2 makes a missing file stop the start.

ADR-0012 R1 carries all four layer tags, because code in any package could read an environment variable or another file. It also covers secrets that are settings, such as a password for the policy store: they have to be in this file too.

Questions for you:

1. Who owns ADR-0012, and who approves it? The record has placeholders for both.
2. Should a file that exists but cannot be read or parsed also stop the start? You mentioned only a missing file, so the record does not decide this case. I suggest adding it, because the service could otherwise start without the operator's settings.
3. Why did you choose a single fixed path, and did you weigh another option, such as environment variable overrides? I had no source for either, so the record gives no reason for the path and lists no alternatives.

I know only the subject of ADR-0006, not its rules. Before you accept ADR-0012, check that no rule there takes a setting, such as the address of a key source, from somewhere other than this file. ADR-0006 is accepted, so such a rule would need a replacement in a new record, not an edit.
