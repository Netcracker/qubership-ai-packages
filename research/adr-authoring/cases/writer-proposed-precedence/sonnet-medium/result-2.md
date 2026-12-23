## Request 1

### File: docs/adr/0012-answer-503-when-policy-store-unreachable.md

````markdown
# Answer HTTP 503 instead of evaluating policy when the policy store is unreachable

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

Policy evaluation reads its policies from a policy store over the network. When the service cannot reach the store, it
has no policy to evaluate.

## Decision

We will answer HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE` instead of evaluating policy when the policy
store is unreachable, and this answer wins over the refusal with HTTP 403.

### Terms

- **policy store**: the network service from which policy evaluation reads its policies.
- **unreachable**: the policy store is unreachable when the service fails to open a connection to it, or receives no
  response from it within `<policy store timeout>`.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). Where a request has a verified token and the policy store is unreachable when policy
  evaluation reads the policies of the endpoint that the request calls, the service answers the request with HTTP 503
  and the reason code `POLICY_STORE_UNAVAILABLE`, and does not evaluate any policy for that request. This rule wins
  over the refusal of a request that policy evaluation does not allow (ADR-0010 R3).

### Justification

A response with HTTP 403 and `POLICY_DENIED` reports that policy denied the request. When the store is unreachable, no
policy was evaluated, so the service has no denial to report (R1). A separate status and reason code let a client tell
an outage from a denial (R1).

### Alternatives considered

- **A1. Answer HTTP 403 with `POLICY_DENIED` when the policy store is unreachable.** Rejected by R1: the response would
  report a denial that no policy made.

## Consequences

Negative:

- A client that branches on `reason` and handles only the codes in the list of ADR-0011 R2 receives a code outside that
  list. In return, it can tell an outage from a denial (R1).

## Open points

- **O1.** What value does `<policy store timeout>` take? The owner decides. It affects R1.
- **O2.** Does a response from the policy store that reports an error count as unreachable? If yes, R1 applies to it.
  If no, no rule states the result and it is the implementer's choice. The record assumes no. The owner decides. It
  affects R1.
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

- [ADR-0012: Answer HTTP 503 instead of evaluating policy when the policy store is unreachable](0012-answer-503-when-policy-store-unreachable.md)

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
  `POLICY_DENIED`, except a request to which ADR-0012 R1 applies. This exception holds only while ADR-0012 R1 binds the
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

- [ADR-0012: Answer HTTP 503 instead of evaluating policy when the policy store is unreachable](0012-answer-503-when-policy-store-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`, except in
  the response that ADR-0012 R1 requires, where it is `POLICY_STORE_UNAVAILABLE`. This exception holds only while
  ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. Its R1 states the 503 and says it wins over the 403 refusal of ADR-0010 R3.

Questions:
- Who is the owner, and who approves the rules? The record has placeholders in **Owner** and **Participants and approvers**, as the other records have those headings.
- What is the policy store timeout (O1)?
- Does an error response from the store count as unreachable (O2)? I assumed it does not.

O1 and O2 keep the record `Proposed` until you answer them.

Two existing records conflicted with the new rule. Both are `Proposed` on this branch, so I edited them in place:
- **ADR-0010 R3**: the 403 now has an exception for the case ADR-0012 R1 covers. The exception holds only while ADR-0012 R1 binds the change.
- **ADR-0011 R2**: its closed list of reason codes now has the same kind of exception for `POLICY_STORE_UNAVAILABLE`.
- Both records gained a **Related ADRs** link to ADR-0012, because their text now cites it.
- Neither title nor Decision sentence became false, so I left them alone.

Accept ADR-0012 together with ADR-0010 and ADR-0011. If either of those were accepted first, it would need a new record for its exception.

This change touches only `docs/adr/`, so it owes no `Implements` or `Defers` trailers. The code change in `internal/policy` and `internal/api` will need them.

## Request 2

### File: docs/adr/0012-configuration-from-one-file.md

````markdown
# Read the configuration only from /etc/token-gate/config.yaml

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves the rules.

## Context

The service takes settings from outside its code when it starts. This record decides the one place it reads them from
and what it does when that place is absent.

## Decision

We will read the configuration of the service only from `/etc/token-gate/config.yaml`, and we will stop the start where
that file is missing.

### Terms

- **configuration**: the values that the service takes from outside its code and outside the requests it serves, to
  decide how it runs. O1 asks whether a file that the configuration names is configuration too.
- **stops the start**: the process exits before it serves a request. Code below the entry point, such as a
  configuration loader, meets a rule that stops the start by returning an error to its caller.

### Rules

#### Source of the configuration

- **R1** (`config`). The service reads its configuration from the file `/etc/token-gate/config.yaml` and from no other
  source, including an environment variable, a command-line argument, and any other file.
- **R2** (`config`). Where no file exists at `/etc/token-gate/config.yaml`, the start stops.

### Justification

One path gives an operator one file to read to learn how an instance is configured (R1). A start that stops on a missing
file cannot run with settings that nobody supplied (R2).

## Consequences

Negative:

- The path is fixed (R1), so a test or a local run needs a file at `/etc/token-gate/config.yaml`.

## Open points

- **O1.** Does a file that `/etc/token-gate/config.yaml` names, such as a file of key material, count as configuration
  under R1? If yes, R1 forbids reading it. If no, R1 does not reach it. The record assumes no. The owner decides. It
  affects R1.
- **O2.** Does a file that exists at `/etc/token-gate/config.yaml` but cannot be read or parsed also stop the start?
  If yes, R2 needs a second case. If no, no rule states the result and it is the implementer's choice. The owner
  decides. It affects R2.
````

### Message to the user

I added ADR-0012 as `Proposed`, with both rules tagged `config` (`internal/config`).

Questions:
- Who is the owner, and who approves the rules? The record has placeholders in **Owner** and **Participants and approvers**, as the other records have those headings.
- Why did the team choose one fixed file? The Justification only follows from the rules. Please give me the team's actual reasons, and any rejected alternative, such as environment overrides.
- Do existing installations get their configuration from somewhere else today? If so, the record needs a rule for what they get on upgrade, and I would add it.

O1 and O2 keep the record `Proposed` until you answer them. I assumed a file that the configuration names is not configuration (O1), and that R2 covers only an absent file (O2).

I could not see the rules of ADR-0006, which is `Accepted`. If one of them loads key sources from an environment variable or a file other than `/etc/token-gate/config.yaml`, it contradicts R1. It would then need a replacement in a new record. Please check it.

This change touches only `docs/adr/`, so it owes no trailers. The code change in `internal/config` will need `Implements: ADR-0012 R1, R2`, with the number of the record as merged.
