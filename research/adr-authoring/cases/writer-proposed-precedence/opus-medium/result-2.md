## Request 1

### File: docs/adr/0012-refuse-with-503-when-the-policy-store-is-unavailable.md

````markdown
# Refuse a request with HTTP 503 when the policy store is unavailable

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <approver role>, <approver account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads the policies it evaluates from a policy store over the network. A request can therefore arrive
at a time when the store cannot be reached. A refusal because a policy denies the request and a refusal because no
policy could be read call for different actions from a client. The first refusal is final for that subject, and the
second can succeed on a retry.

## Decision

We will refuse a request with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE` when the policy store is
unavailable for it, and we will evaluate no policy for that request.

### Terms

- **policy store unavailable**: policy evaluation reads the policies of the endpoint a request calls from the policy
  store, and the read fails. A read fails when the connection to the store fails, when the read does not complete
  within the timeout that policy evaluation sets for it, or when the store returns an error. A read that completes is
  not unavailability, also where it returns no policy for the endpoint.

### Rules

#### Unavailable policy store

- **R1** (`policy`, `api`). A request for which the policy store is unavailable is refused with HTTP 503 and the reason
  code `POLICY_STORE_UNAVAILABLE`. Policy evaluation evaluates no policy for that request, including a built-in
  default policy.

### Implementation notes

Adds no requirement. Policy evaluation can return an unavailable store as an error of its own, distinct from a deny.
The handler in `internal/api` can then map that error to the response.

### Justification

A 403 with `POLICY_DENIED` tells a client that the subject has no access, which is false during an outage of the store.
A 503 tells the client that a retry can succeed (R1). For this reason R1 takes precedence over the refusal of ADR-0010
R3. A built-in default policy would decide access by a policy that no one set for the endpoint (R1).

### Alternatives considered

- **A1. Refuse with HTTP 403 and `POLICY_DENIED` when the store is unavailable.** Rejected by R1: a client cannot tell
  an outage from a denial.
- **A2. Forward the request to the backend when the store is unavailable.** Rejected by R1: the request is refused, and
  the backend trusts every request it receives.
- **A3. Evaluate a built-in default policy when the store is unavailable.** Rejected by R1: the default decides access
  for endpoints whose policies no one has read.

## Consequences

Positive:

- A client can retry a request that failed during an outage of the store, and leave a denied request alone.

Negative:

- During an outage of the policy store, every request that reaches policy evaluation is refused, also for a subject
  whose access the store's policies would allow (R1).
- A client written against the reason codes of ADR-0011 R2 receives `POLICY_STORE_UNAVAILABLE`, a code it does not
  handle yet.

## Open points

- **O1.** Which failures of the store count as unavailability. The term assumes that an error returned by the store
  counts, together with a failed connection and a read past its timeout. The other answer counts only a failed
  connection and a read past its timeout, and leaves the response to an error from the store to the implementation.
  The owner decides. Affects R1.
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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unavailable](0012-refuse-with-503-when-the-policy-store-is-unavailable.md)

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
  `POLICY_DENIED`, except a request that ADR-0012 R1 covers, for as long as ADR-0012 R1 binds the change.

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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unavailable](0012-refuse-with-503-when-the-policy-store-is-unavailable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from a closed set of codes.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in a
  response that ADR-0012 R1 covers, for as long as ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012, which has one rule. R1 says that a request is refused with HTTP 503 and `POLICY_STORE_UNAVAILABLE` when the policy store is unavailable, and that no policy is evaluated for that request (no built-in default either).

Two rules on this branch decide the same case, and both records are `Proposed`. So I edited them in this change instead of leaving the rules in conflict:

- **ADR-0010 R3:** this rule requires a 403 for any request that policy evaluation does not allow. It now has an exception for a request that ADR-0012 R1 covers. The exception holds only while ADR-0012 R1 binds the change.
- **ADR-0011 R2:** this rule's closed list of reason codes would forbid `POLICY_STORE_UNAVAILABLE`. It now has the same kind of exception.
- **ADR-0011 Decision sentence:** I changed "from one closed list" to "from a closed set of codes", because the list in R2 no longer holds every code.
- **Related ADRs:** ADR-0010 and ADR-0011 each gained a line that links ADR-0012.

Questions:

1. **Owner and approvers.** Who owns ADR-0012, and who approves it? I left placeholders. @platform-architect, who owns ADR-0010, and @api-owner, who owns ADR-0011, seem the likely approvers.
2. **Open point O1.** Should an error returned by a store you can reach count as "unavailable", or only a failed connection and a timeout? The record assumes it counts. The record stays `Proposed` until you answer.
3. **Justification.** Please check that it matches your reasons. I wrote it from the request: a client can retry after an outage, but a denial is final.

## Request 2

### File: docs/adr/0012-read-configuration-only-from-etc-token-gate.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <approver role>, <approver account>: approves the rules.

## Context

The service reads settings at start, and `internal/config` holds the code that reads them. When a setting can come from
more than one source, such as a file, an environment variable, and a command-line flag, an operator has to work out
which source set the value in effect.

## Decision

We will read the configuration of the service from `/etc/token-gate/config.yaml` alone, and stop the start where the
service cannot read that file.

### Terms

- **configuration**: the settings that the code of token-gate reads to decide how the service behaves. Settings that
  the Go runtime or the standard library reads by itself, such as `GOMAXPROCS` and `GODEBUG`, are not configuration. A
  file whose path a setting names, such as a key file, is not configuration either: the setting is configuration, and
  the file is data.
- **stops the start**: the process exits before it serves a request. `internal/config` meets a rule that requires it
  by returning an error.

### Rules

#### Source of the configuration

- **R1** (`config`). The service reads its configuration from the file `/etc/token-gate/config.yaml` and from no other
  source, such as another file, an environment variable, or a command-line flag.
- **R2** (`config`). Where no file exists at `/etc/token-gate/config.yaml`, or the process cannot read the file at that
  path, the service stops the start.

### Implementation notes

Adds no requirement. Keep the path in one constant in `internal/config`. A test can pass YAML content to the parser
directly, so no test needs a file at that path.

### Justification

With one source, an operator finds every setting in effect in one file (R1). Without the file, the service would check
tokens against settings that no one chose, so the start stops (R2).

### Alternatives considered

- **A1. Select the configuration file with a `--config` flag or an environment variable.** Rejected by R1.
- **A2. Let environment variables override settings from the file.** Rejected by R1.
- **A3. Start with built-in defaults where the file is missing.** Rejected by R2.

## Consequences

Negative:

- To start the service locally or in an end-to-end test, a file must exist at `/etc/token-gate/config.yaml`, because
  no flag or environment variable selects another file (R1).
- An installation that runs the service today without a file at that path, or that sets settings through environment
  variables, stops the start after the upgrade (R1, R2).

## Open points

- **O1.** Does a file that exists but that the process cannot read stop the start in the same way as a missing file? R2
  assumes that it does. The other answer limits R2 to a missing file and leaves an unreadable file to the
  implementation. The owner decides. Affects R2.
````

### Message to the user

I added ADR-0012, which has two rules. R1 says the configuration comes only from `/etc/token-gate/config.yaml`, with no other file, environment variable, or flag. R2 says that a missing file stops the start. I tagged both rules `config` (`internal/config`).

Questions:

1. **Owner and approvers.** Who owns this record, and who approves it? I left placeholders.
2. **Open point O1.** Should a file that exists but can't be read also stop the start? R2 assumes it should. The record stays `Proposed` until you answer.
3. **Context and justification.** I wrote both without seeing the code, so please check them against your reasons. In particular, can the service take settings from environment variables or flags today? If it can, existing installations stop the start after the upgrade, as the Negative consequences say.
4. **ADR-0006.** I couldn't read the rules of `0006-trusted-key-sources.md`. If that record requires a key source to be configured somewhere other than this file, such as an environment variable, it conflicts with R1. ADR-0006 is `Accepted`, so that rule would need a replacement rule, not an edit.
