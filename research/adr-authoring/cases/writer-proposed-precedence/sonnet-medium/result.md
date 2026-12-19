## Request 1

### File: docs/adr/0012-refuse-with-503-where-policy-store-is-unreachable.md

````markdown
# Refuse a request with HTTP 503 where the policy store is unreachable

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads the policies of the endpoint a request calls from a policy store over the network. Where the
store cannot be reached, policy evaluation has no policy to apply, so no policy has refused the request. The refusal of
a request that policy evaluation does not allow (ADR-0010 R3) can be read as covering such a request, and a client that
receives its 403 would conclude that policy refused its subject. Clients branch on the cause of a refusal (ADR-0011).

## Decision

We will refuse a request with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`, instead of evaluating its policy,
where the policy store is unreachable.

### Terms

- **policy store unreachable**: the read of the policies of an endpoint from the policy store fails because no
  connection to the store is made, or because no response arrives within `<policy store read timeout>`. A response that
  the store sends, an error response included, does not make the store unreachable.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). Where the policy store is unreachable when policy evaluation reads the policies of the
  endpoint that a request calls, the service does not evaluate the policy for that request and refuses it with HTTP 503
  and the reason code `POLICY_STORE_UNAVAILABLE`. For that request, this refusal replaces the refusal of a request that
  policy evaluation does not allow (ADR-0010 R3).

### Justification

A 403 with `POLICY_DENIED` says that policy refused the subject. Where the store is unreachable no policy has refused
anything, so the client needs a status and a reason code that name the store as the cause (R1).

### Alternatives considered

- **A1. Answer 403 with `POLICY_DENIED` where the policy store is unreachable.** Rejected by R1: the client could not
  tell a denied subject from an unavailable store.

## Consequences

Negative:

- A client that handles every reason code of the closed list of ADR-0011 R2 must handle one more.

## Open points

- **O1.** The value of `<policy store read timeout>` in the term **policy store unreachable**. The owner of this record
  decides. It affects R1.
- **O2.** The record assumes that an error response from the policy store does not make the store unreachable, so R1
  does not apply to it. The other answer is that an error response of the store also counts. The owner of this record
  decides. It affects R1.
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

- [ADR-0012: Refuse a request with HTTP 503 where the policy store is unreachable](0012-refuse-with-503-where-policy-store-is-unreachable.md)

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
  `POLICY_DENIED`, except a request that ADR-0012 R1 (the refusal where the policy store is unreachable) refuses. This
  exception holds only while ADR-0012 R1 binds the change.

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

- [ADR-0012: Refuse a request with HTTP 503 where the policy store is unreachable](0012-refuse-with-503-where-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in
  the response that ADR-0012 R1 (the refusal where the policy store is unreachable) requires, where it is
  `POLICY_STORE_UNAVAILABLE`. This exception holds only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`, with one rule, R1. Where the policy store is unreachable, the service skips policy evaluation and answers 503 with `POLICY_STORE_UNAVAILABLE`. R1 says it replaces the 403 of ADR-0010 R3 for that request.

Two other records contradicted R1, and both are `Proposed` on this branch. I edited them as the precedence rule requires.
- **ADR-0010 R3:** I added an exception that points at ADR-0012 R1.
- **ADR-0011 R2:** its closed list of reason codes did not include `POLICY_STORE_UNAVAILABLE`, so I added an exception for that code.

Both exceptions hold only while ADR-0012 R1 binds the change. Both records also gained a link to ADR-0012 under Related ADRs. Their titles and Decision sentences stay true, so I left them unchanged.

Questions:
1. Who owns ADR-0012, and who approves it? The Owner and Participants headings hold placeholders until you tell me.
2. What is the policy store read timeout (O1)? It is a visible placeholder, `<policy store read timeout>`.
3. Does an error response from the store, such as a 500, also count as unreachable (O2)? I assumed it does not.

The status stays `Proposed` until both open points are closed. No Confirmation section exists yet, because no check exists.

### Message to the user (end of Request 1)

## Request 2

### File: docs/adr/0012-read-configuration-only-from-config-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

## Context

The service needs settings that an operator chooses for each deployment, and it can read them from several kinds of
source, such as a file, environment variables, or command-line flags.

## Decision

We will read the configuration of the service only from the file `/etc/token-gate/config.yaml`, and we will stop the
start where that file is missing.

### Terms

- **configuration**: a value that code of this repository reads to set a behavior of the service, and that an operator
  can change without a rebuild. A value that the Go runtime or a library reads on its own, such as `HTTP_PROXY` read by
  `net/http`, is not configuration.
- **stops the start**: the process exits with a non-zero status before it serves a request. A library below the entry
  point meets it by returning an error.

### Rules

#### Source of the configuration

- **R1** (`config`). The service reads its configuration from the file `/etc/token-gate/config.yaml` and from no other
  source: not from an environment variable, a command-line flag, or another file.
- **R2** (`config`). Where the file `/etc/token-gate/config.yaml` does not exist, the service stops the start.

### Justification

A single fixed path leaves one place to look for the configuration in effect (R1). A stop at the start where the file
is missing keeps the service from running on values that nobody chose (R2).

### Alternatives considered

- **A1. Let an environment variable or a flag override a value of the file.** Rejected by R1: the configuration in
  effect would no longer be in one place.
- **A2. Start with built-in defaults where the file is missing.** Rejected by R2.

## Consequences

Negative:

- A deployment cannot give the service its configuration through an environment variable, a flag, or a file at another
  path, and it has to provide the file at `/etc/token-gate/config.yaml`. This includes a container that now takes its
  settings from the environment (R1).

## Open points

- **O1.** The record assumes that no existing installation configures the service through an environment variable, a
  flag, or another file. If one does, an installation upgrading under R1 loses those values, and a rule has to state
  what such an installation gets. The owner of this record decides. It affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`, with two rules in the `config` layer. R1 says the only source is `/etc/token-gate/config.yaml`. R2 says a missing file stops the start. The README needs no change.

I made several choices you should check:
- **Owner and approvers:** who owns this record, and who approves it? Those headings hold placeholders until you tell me.
- **Reasons:** the Justification and the rejected alternatives are my inference, because your request gave no reasons. Please confirm or correct them.
- **O1, upgrade behavior:** does the service read configuration from an environment variable, a flag, or another file today? I assumed it does not. If it does, installations lose those values on upgrade, and a rule has to say what they get. The status stays `Proposed` until O1 is closed.
- **Library environment variables:** I defined "configuration" so that a value read by a library or the Go runtime on its own, such as `HTTP_PROXY`, is not covered by R1. Say so if you want those covered.
- **Unspecified cases:** a file that exists but is unreadable, empty, or invalid YAML has no rule. That is the implementer's choice. I can add a rule if you want it.
- **ADR-0006:** I could not read it, only its description. If it lets key sources be configured outside this file, it contradicts R1, and the accepted rule would need a replacement. Please check it.
