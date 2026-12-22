## Request 1

### File: docs/adr/0012-refuse-with-503-when-the-policy-store-is-unreachable.md

````markdown
# Refuse a request with HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<owner's GitHub account>

### Participants and approvers

- <role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads its policies from a policy store over the network. When the store or the network path to it is
down, policy evaluation cannot read the policies it needs, so it cannot decide whether a request may call its endpoint.

Clients of the service branch on the cause of a refusal. A client that gets a refusal needs to tell whether its subject
lacks access or whether the service could not decide. In the first case, retrying does not help. In the second case, a
retry can succeed later. Under RFC 9110, HTTP 503 means that the server cannot handle the request because of a
temporary condition.

## Decision

We will refuse a request with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE` when the policy store is
unreachable for it, instead of evaluating a policy for the request.

### Terms

- **policy store unreachable**: the policy store is unreachable for a request when policy evaluation reads the policies
  it needs for that request from the policy store and the read ends without a response from the store. This happens when
  the connection cannot be opened, or when it fails or times out before a response arrives. A request that policy
  evaluation decides without reading from the policy store is outside this term.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). Where the policy store is unreachable for a request, policy evaluation reaches neither an
  allow nor a deny decision for the request, and the request is refused with HTTP 503 and the reason code
  `POLICY_STORE_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Let policy evaluation return a distinct error for an unreachable policy store, separate from a deny
result, and let the API layer map that error to the response that R1 requires.

### Justification

A 403 tells the client that its subject lacks access. That claim is false when policy evaluation never read the
policies. A 503 with its own reason code tells the client that the service could not decide and that a later retry can
succeed (R1). For this reason, R1 decides these requests and the refusal of ADR-0010 R3 does not.

### Alternatives considered

- **A1. Refuse the request with HTTP 403 and `POLICY_DENIED`, as for a request that policy evaluation denies.** Rejected
  by R1. The client would treat a temporary outage of the policy store as a lasting lack of access.
- **A2. Evaluate the request against no policies, or against the policies that the read returned before it failed.**
  Rejected by R1. The result would depend on how much of the read succeeded, and not on the policies of the endpoint.
- **A3. Forward the request to the backend while the policy store is unreachable.** Rejected by the forwarding rule of
  ADR-0010 R1. The backend trusts every request it receives.

## Consequences

Positive:

- A client can retry a refusal for `POLICY_STORE_UNAVAILABLE` later, and keep treating `POLICY_DENIED` as final (R1).

Negative:

- While the policy store is unreachable, the service refuses every request that needs a read from the store, including
  requests that the policies would allow (R1). An outage of the policy store therefore blocks access to the backend.
  In return, no request reaches the backend without a decision from policy evaluation.

## Open points

- **O1.** Does an error response from the policy store, such as HTTP 500 from the store, also make the store
  unreachable for the request? The answers under consideration are "no", which this record assumes in the term
  **policy store unreachable**, and "yes", which extends the term to error responses. The approvers of this record
  decide. The answer affects R1.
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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-the-policy-store-is-unreachable.md)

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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from a closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except
  in the response that ADR-0012 R1 requires. This exception holds only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. It has one rule (R1): when the policy store is unreachable, the request gets HTTP 503 with `POLICY_STORE_UNAVAILABLE`, and policy evaluation makes no decision for it.

The new rule conflicts with two rules in records that are still `Proposed` on this branch, so I edited both records:

- **ADR-0010 R3:** I added an exception for requests that ADR-0012 R1 covers. Without it, R3 would still require 403 `POLICY_DENIED` for those requests. This is how the 503 wins over the 403.
- **ADR-0011 R2:** I added an exception for the response that ADR-0012 R1 requires, because `POLICY_STORE_UNAVAILABLE` is not in R2's closed list.
- **ADR-0011's Decision sentence:** I changed "one closed list" to "a closed list", since the exception makes the old wording false.
- **Both records:** I added a link to ADR-0012 under **Related ADRs**.

Each exception holds only while ADR-0012 R1 binds a change.

Questions for you:

1. **Owner and approvers:** who owns ADR-0012, and who approves it? I left placeholders in **Owner** and **Participants and approvers**. Since the record changes ADR-0010 R3 and ADR-0011 R2, @platform-architect and @api-owner seem likely, but I didn't fill them in without your say.
2. **Error responses from the store (O1):** should an error response from the policy store, such as a 500, also count as unreachable? The record assumes it doesn't. The record stays `Proposed` until this is answered.
3. **Today's behavior:** what does the service return now when the policy store is down? If clients get something other than 503 today, this record changes the answer they get. I'd add that case and the test that shows it under **Negative**.
4. **Justification:** you didn't give a reason for preferring 503 over 403. The **Justification** is my own reasoning, so please check it.

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner's GitHub account>

### Participants and approvers

- <role>, <GitHub account>: approves the rules.

## Context

The service needs its configuration when it starts, before it checks the token of the first request. To know the
configuration of a running instance, an operator has to know every place that the service reads a setting from.

## Decision

We will read the configuration of the service only from the file `/etc/token-gate/config.yaml`, and stop the start when
that file is missing.

### Terms

- **configuration source**: anything outside the service binary that the service reads a setting from, such as a file,
  an environment variable, a command-line flag, or a network service. A default value in the code is not a
  configuration source.
- **missing**: the configuration file is missing when no file exists at `/etc/token-gate/config.yaml`. A symbolic link
  at that path whose target does not exist counts as missing.
- **stops the start**: the process exits before it serves a request. Code in `internal/config` meets this by returning
  an error to the entry point.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration from the file `/etc/token-gate/config.yaml` and from no other
  configuration source.
- **R2** (`config`). Where the configuration file `/etc/token-gate/config.yaml` is missing when the service starts, the
  service stops the start.

### Implementation notes

Adds no requirement. Let `internal/config` take the path as a constant and return an error when no file exists at that
path. Let the entry point exit on that error before it opens its listener. Tests can pass other files to the parser in
`internal/config` directly.

### Justification

With one configuration source, the file shows the whole configuration of a running instance (R1). Stopping the start
when the file is missing keeps the service from running without the configuration its operator wrote for it (R2).

### Alternatives considered

- **A1. Let a command-line flag or an environment variable point at another configuration file.** Rejected by R1.
- **A2. Let environment variables override settings from the file.** Rejected by R1.
- **A3. Start with default values when the file is missing.** Rejected by R2.

## Consequences

Negative:

- Every instance needs the file at `/etc/token-gate/config.yaml`. Two instances on one host need separate file systems,
  such as separate containers. A setting that a deployment would pass as an environment variable, such as a secret
  mounted into the environment, has to be written into the file instead (R1). In return, the file is the only place to
  look for a setting.

## Open points

- **O1.** Does a file that exists at `/etc/token-gate/config.yaml` but cannot be read, for example because of its
  permissions, also stop the start? The answers under consideration are "yes", which would extend R2, and "no", which
  leaves that case to the implementer. The approvers of this record decide. The answer affects R2.
- **O2.** This record assumes that a default value in the code may fill a setting that the file leaves out, so a default
  is not a configuration source. The alternative is that the file must give every setting. The approvers of this record
  decide. The answer affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`, with two rules:

- **R1:** the service reads its configuration from `/etc/token-gate/config.yaml` and from no other source.
- **R2:** a missing file stops the start.

None of the existing records has a rule about configuration sources, so no other record needed an edit.

Questions for you:

1. **Owner and approvers:** who owns this record, and who approves it? I left placeholders in **Owner** and **Participants and approvers**.
2. **Open points:** the record stays `Proposed` until both are answered.
   - **O1:** should a file that exists but can't be read also stop the start?
   - **O2:** may defaults in the code fill settings that the file leaves out?
3. **Current configuration sources:** does the service read its configuration from anywhere else today, such as environment variables, a flag, or another path? If it does, existing installations break on upgrade. The record then needs a rule for what an existing installation gets on upgrade, and a **Negative** entry that cites it.
4. **Reasons:** you didn't give reasons for the fixed path or for stopping the start. The **Justification** and the **Alternatives considered** are my own reasoning, so please confirm or correct them.

I didn't add a rule that the error for a missing file must name the path. The process exits anyway, so the failure is visible without a rule, and a rule would cost a check on every change.
