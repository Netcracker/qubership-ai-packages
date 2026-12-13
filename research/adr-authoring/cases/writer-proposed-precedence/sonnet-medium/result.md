## Request 1

### File: docs/adr/0012-answer-503-when-policy-store-unreachable.md

````markdown
# Answer HTTP 503 with `POLICY_STORE_UNAVAILABLE` while the policy store is unreachable

## Status

Proposed

### Owner

@<owner>

### Participants and approvers

- <role>, @<account>: approves R1.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads the policies of an endpoint from a policy store over the network, so the store can be
unreachable while the service itself runs. Policy evaluation then has no policy to evaluate. A client that receives a
refusal for this cause cannot tell an outage, which a retry can outlast, from a denial.

## Decision

We will answer a request with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`, instead of evaluating the policy,
where the policy store is unreachable. This answer takes precedence over the refusal of a request that policy evaluation
does not allow.

### Terms

- **policy store unreachable**: the service sends a read to the policy store and gets no response, because the
  connection fails or because `<policy store timeout>` passes without a response. A response from the store, whatever
  its content, is not covered.

### Rules

#### Unreachable policy store

- **R1** (`api`, `policy`). Where the policy store is unreachable when policy evaluation reads the policies of the
  endpoint that a request calls, the service answers the request with HTTP 503 and the reason code
  `POLICY_STORE_UNAVAILABLE`, and evaluates no policy for that request.

### Justification

A client can retry after an outage and cannot after a denial, so an outage needs its own status and reason code (R1).
R1 takes precedence over the refusal of a request that policy evaluation does not allow (ADR-0010 R3), and it adds one
value to the closed list of reason codes (ADR-0011 R2). Both of those rules carry an exception that points at R1.

### Alternatives considered

- **A1. Refuse with HTTP 403 and `POLICY_DENIED` where the store is unreachable, as for any request that policy
  evaluation does not allow.** Rejected by R1: a client would read an outage as a denial.
- **A2. Forward the request to the backend where the store is unreachable.** Rejected by R1: the request gets the 503
  answer, not the backend's.

## Consequences

Negative:

- While the store is unreachable, the service refuses every request that needs a policy, including requests that policy
  evaluation would allow (R1).
- A client that branches on `reason` can receive a value that was not in the list it handled before (R1).

## Open points

- **O1.** Does a response from the policy store that reports an error, such as HTTP 500, count as unreachable? The
  record assumes it does not. The owner decides. It affects the term **policy store unreachable** and R1.
- **O2.** What is the value of `<policy store timeout>`? The owner decides. It affects the term **policy store
  unreachable** and R1.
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

- [ADR-0012: Answer HTTP 503 with `POLICY_STORE_UNAVAILABLE` while the policy store is unreachable](0012-answer-503-when-policy-store-unreachable.md):
  R3 gives way to R1 of ADR-0012 in the case that R1 covers.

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
  `POLICY_DENIED`, except a request that ADR-0012 R1 covers, which gets the answer of ADR-0012 R1. This exception holds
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

- [ADR-0012: Answer HTTP 503 with `POLICY_STORE_UNAVAILABLE` while the policy store is unreachable](0012-answer-503-when-policy-store-unreachable.md):
  R2 gains the reason code of R1 of ADR-0012.

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`. In the
  response that ADR-0012 R1 requires, the value is `POLICY_STORE_UNAVAILABLE`. This exception holds only while
  ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. Its R1 answers HTTP 503 with `POLICY_STORE_UNAVAILABLE` and evaluates no policy for that request.

ADR-0010 and ADR-0011 are `Proposed` records on this branch, and both conflict with R1. So I edited both:

- **ADR-0010 R3:** it gains an exception that gives way to ADR-0012 R1, because policy evaluation allows nothing without a policy, so R3 would otherwise answer 403.
- **ADR-0011 R2:** its closed list of reason codes gains `POLICY_STORE_UNAVAILABLE` for the response that ADR-0012 R1 requires.
- **Both records:** each gains a **Related ADRs** line that links ADR-0012.

Each exception holds only while ADR-0012 R1 binds the change. If another open change edits ADR-0010 or ADR-0011, it needs the same exception.

Questions:

- Who owns ADR-0012, and who approves it? The owner and approver lines are placeholders. The platform architect and the API owner may be the right approvers, since the change touches their rules.
- **O1:** Should an error response from the policy store, such as HTTP 500, count as unreachable? I assumed it doesn't.
- **O2:** What is the policy store timeout? I left it as `<policy store timeout>`.

Code that implements R1 should end its commit message and pull request description with `Implements: ADR-0012 R1`.

## Request 2

### File: docs/adr/0012-read-configuration-only-from-config-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml` and stop the start where the file is missing

## Status

Proposed

### Owner

@<owner>

### Participants and approvers

- <role>, @<account>: approves R1 and R2.

## Context

The service reaches a policy store over the network, so it needs settings from its operator, such as where to reach
that store.

## Decision

We will read the configuration of the service only from the file `/etc/token-gate/config.yaml`, and we will stop the
start where that file is missing.

### Terms

- **configuration**: a value that the code of the service reads to choose its behavior, such as the address of the
  policy store. A variable that the Go runtime or a library reads on its own, such as `HTTP_PROXY`, is not
  configuration.
- **stops the start**: the process exits before it serves a request. A function in `internal/config` that loads the
  configuration meets it by returning an error.

### Rules

#### Source of the configuration

- **R1** (`config`). The service reads its configuration from the file `/etc/token-gate/config.yaml` and from no other
  source, whether an environment variable, a command-line flag, or another file.
- **R2** (`config`). Where the file `/etc/token-gate/config.yaml` does not exist, the service stops the start.

### Justification

One file gives an operator one place to find every setting (R1). A service that stops the start without the file never
runs on settings that its operator did not supply (R2).

### Alternatives considered

- **A1. Read environment variables beside the file.** Rejected by R1: a setting could then come from two places.
- **A2. Start with built-in defaults where the file is missing.** Rejected by R2.

## Consequences

Negative:

- An installation that supplies settings by an environment variable, a flag, or another file must move them into
  `/etc/token-gate/config.yaml` (R1).
- An installation without that file stops the start on upgrade (R2).

## Open points

- **O1.** Does a variable that the Go runtime or a library reads on its own, such as `HTTP_PROXY`, count as
  configuration? The record assumes it does not. The owner decides. It affects the term **configuration** and R1.
- **O2.** May a setting that the file leaves out take a built-in default? The record assumes the code of the service
  may define such defaults, and that they are not a source in the sense of R1. The owner decides. It affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`, with R1 (the only source is the file) and R2 (a missing file stops the start). No repository record binds this case that I could see. I did not have the rules of ADR-0006, so please check that none of them names another configuration source, for example for key sources.

Questions:

- Who owns ADR-0012, and who approves it? The owner and approver lines are placeholders.
- **O1:** Does `HTTP_PROXY` or any variable that the Go runtime or a library reads on its own count as configuration? I assumed it doesn't.
- **O2:** May a setting that the file leaves out take a built-in default? I assumed it may, and that such a default is not a source under R1.
- Should an unreadable or invalid file also stop the start? You asked only about a missing file, so I wrote no rule for the other cases.
- How do installations get their settings today? The **Negative** consequences assume some use environment variables, flags, or other files. Please correct them if that is wrong.

I wrote the Justification and the alternatives from the decision itself. Please replace them with your own reasons where they differ.

Code in `internal/config` that implements the record should end its commit message and pull request description with `Implements: ADR-0012 R1, R2`.
