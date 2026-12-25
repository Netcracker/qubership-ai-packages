## Request 1

### File: docs/adr/0012-answer-503-when-the-policy-store-is-unreachable.md

````markdown
# Answer HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

`<GitHub account of the owner>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads its policies from a policy store over the network, so a read can fail for a reason that has
nothing to do with the request.

## Decision

We will answer a request with HTTP 503 and a reason code of its own, instead of evaluating the policy, when the policy
store is unreachable.

### Terms

- **unreachable**: the policy store is unreachable for a request when the service reads the policies for that request
  and cannot establish a connection to the store, loses the connection before the response is complete, or has no
  complete response after `<policy store timeout>`. A store that returns a complete error response is reachable.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate the policy
  for that request and answers it with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

## Consequences

Negative:

- While the policy store is unreachable, the service also refuses requests that the policy would allow (R1).

## Open points

- **O1.** How long does the service wait for a complete response before the policy store counts as unreachable? The
  answers are a fixed duration, or a configuration setting with a default. The owner of this record decides. Affects R1.
- **O2.** Does a policy store that returns a complete error response count as unreachable? The record assumes that it
  does not. The other answer is that it does, and R1 then covers that case too. The owner of this record decides.
  Affects R1.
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

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-the-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`, except a request whose response ADR-0012 R1 decides. This exception holds only while ADR-0012 R1
  binds the change.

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

- [ADR-0012: Answer HTTP 503 when the policy store is unreachable](0012-answer-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in a
  response that ADR-0012 R1 decides, where the closed list also contains the reason code that ADR-0012 R1 names. This
  exception holds only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 holds the 503 answer and its reason code.

I also edited two existing records, which I could do in place because both are still `Proposed`:

- **ADR-0010 R3** has an exception for the requests that ADR-0012 R1 decides, so the 503 wins over the 403.
- **ADR-0011 R2** is a closed list of reason codes that would have forbidden `POLICY_STORE_UNAVAILABLE`. It now admits the code that ADR-0012 R1 names.

Both exceptions apply only while ADR-0012 R1 binds a change. The owners of those records, @platform-architect and @api-owner, should review the edits.

I need these answers from you:

1. Who owns ADR-0012, and who approves it? The record has placeholders for both.
2. How long does the service wait for the policy store before it counts as unreachable? Is that a fixed duration or a setting? (ADR-0012 O1)
3. Does a store that responds with an error, such as its own HTTP 500, count as unreachable? I assumed it does not, so ADR-0012 R1 does not cover that case. (ADR-0012 O2)
4. Why did you choose 503 over the 403, and did you weigh other options, such as evaluating against cached policies? You gave no reasons, so the record has no Justification or Alternatives considered section.

Questions 2 and 3 are open points and block `Accepted` until they are settled.

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

`<GitHub account of the owner>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves the rules.

## Context

An operator configures each installation of the service. Where the service reads its configuration, and what it does
when the configuration is missing, determine what the operator has to deploy with it.

## Decision

We will read the configuration of the service from one file at a fixed path, and we will not start the service without
that file.

### Terms

- **configuration**: the values of all settings that the code of this repository defines for an operator to set. Policies
  in the policy store and variables that only the Go runtime or standard library reads, such as `GOMAXPROCS`, are not
  configuration.
- **stops the start**: the process exits before it serves a request. Code below the entry point meets this by returning
  an error that makes the entry point exit.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`. A value supplied in any
  other way, such as in an environment variable, a command-line flag, or another file, has no effect on the
  configuration.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

## Consequences

Negative:

- An installation that supplies its configuration in any other way needs the file before it upgrades to a version that
  follows this record. Without the file, the upgrade stops the start (R2). With the file, values supplied elsewhere have
  no effect (R1).
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 makes `/etc/token-gate/config.yaml` the only source of configuration, and ADR-0012 R2 covers the missing file. No other file changes.

Two effects to check before you approve it:

- **Secrets:** ADR-0012 R1 covers every setting that the repository's code defines. A secret that an operator sets must therefore also be in the file, not in an environment variable.
- **Unreadable or invalid file:** ADR-0012 R2 covers only a missing file, as you asked. The record leaves the handling of a file that exists but cannot be read or parsed to the implementer.

I need these answers from you:

1. Who owns ADR-0012, and who approves it? The record has placeholders for both.
2. Should an unreadable or invalid file stop the start too? If so, I will add a rule.
3. Why did you choose a single fixed file, and did you weigh other options, such as environment variables or a path given by a flag? You gave no reasons, so the record has no Justification or Alternatives considered section.
4. Does any rule of ADR-0006 take a key source from somewhere other than this file, such as an environment variable? I had only a summary of that record. ADR-0006 is `Accepted`, so a conflicting rule would need a replacement in a new record.
