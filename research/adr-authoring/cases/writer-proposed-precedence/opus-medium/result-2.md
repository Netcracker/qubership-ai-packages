## Request 1

### File: docs/adr/0012-answer-503-when-policy-store-is-unreachable.md

````markdown
# Answer HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)

## Context

Policy evaluation reads its policies from a policy store over the network. A request with a verified token can therefore
arrive while the service cannot read the policies that decide it.

## Decision

We will answer a request with HTTP 503 and a reason code of its own, without evaluating a policy, when the policy store
is unreachable.

### Terms

- **unreachable**: the policy store is unreachable for a request when the attempt to read the policies for that request
  ends without a complete response from the store. Examples are a failed name lookup, a refused connection, a connection
  that breaks during the response, and no complete response within `<policy store timeout>`. A store that returns a
  complete error response is reachable.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). When the policy store is unreachable for a request, the service does not evaluate a policy
  for the request and answers it with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`.

### Justification

Clients branch on the cause of a refusal. The response of ADR-0010 R3 would report a policy decision that the service
never made (R1).

## Open points

- **O1.** How long does the service wait for a complete response before the policy store counts as unreachable? The value
  replaces `<policy store timeout>` in the definition of "unreachable". The owner of this record decides. Affects R1.
- **O2.** Does a policy store that returns a complete error response, such as HTTP 500, count as unreachable? The record
  assumes that it does not. The alternative is to count such a response as unreachable, so that R1 covers it too. The
  owner of this record decides. Affects R1.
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
  `POLICY_DENIED`. While ADR-0012 R1 binds the change, a request that ADR-0012 R1 covers is an exception, and
  ADR-0012 R1 decides its response.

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
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`. While
  ADR-0012 R1 binds the change, the list also includes the reason code that ADR-0012 R1 names, for the response that
  ADR-0012 R1 requires.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 requires the 503 with `POLICY_STORE_UNAVAILABLE` when the policy store is unreachable.

I also edited two `Proposed` records that contradicted it:

- **ADR-0010 R3** required a 403 for every request that policy evaluation does not allow. It now has an exception for the requests that ADR-0012 R1 covers. @platform-architect approves that record.
- **ADR-0011 R2** has a closed list of reason codes that did not include the new one. The list now includes the code that ADR-0012 R1 names, for that response only. @api-owner approves that record.

Both exceptions apply only while ADR-0012 R1 binds a change. I added a link to ADR-0012 in each record; their other rules are unchanged.

You gave no reason for choosing 503 over 403, so I inferred the Justification from the Context of ADR-0011: a 403 would report a policy decision that was never made. Please correct it if your reason was different.

Questions for you:

1. Who owns ADR-0012, and who approves it? The record has placeholders for both.
2. How long should the service wait for the policy store before it counts as unreachable (ADR-0012 O1)?
3. Should a complete error response from the store, such as HTTP 500, also lead to the 503 (ADR-0012 O2)? I assumed that it does not. In that case, no rule of ADR-0012 decides the response.
4. Did you consider evaluating against the last policies the service read successfully? If so, tell me why you rejected it, and I will add it under Alternatives considered.

ADR-0012 cannot be accepted until ADR-0012 O1 and ADR-0012 O2 are settled.

## Request 2

### File: docs/adr/0012-read-configuration-from-one-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves the rules.

## Context

A service can take its settings from several places, such as files, environment variables, and command-line flags. Where
it reads more than one, an operator has to know their order of precedence to tell which value is in effect.

## Decision

We will read the configuration of the service from the file `/etc/token-gate/config.yaml` and from no other source, and
we will not start the service without that file.

### Terms

- **configuration**: every value that an operator sets to change what the service does, credentials included. The
  policies in the policy store are not configuration, and neither are the environment variables that the Go runtime or
  the Go standard library reads itself, such as `GOMAXPROCS`.
- **stops the start**: the process exits before it serves a request. Code below the entry point of the program meets a
  rule with this outcome by returning an error that makes the entry point exit.

### Rules

#### Configuration source

- **R1** (`config`). The service reads its configuration only from `/etc/token-gate/config.yaml`. A configuration value
  supplied in any other way, such as in an environment variable, a command-line flag, or another file, has no effect.
- **R2** (`config`). A missing `/etc/token-gate/config.yaml` stops the start.

## Open points

- **O1.** Which values count as configuration? The record assumes that credentials do, so they are read from the file
  too, and that the environment variables that the Go runtime or the Go standard library reads itself do not. The
  alternatives are to let credentials come from another source, and to forbid the use of those environment variables.
  The owner of this record decides. Affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`. ADR-0012 R1 makes `/etc/token-gate/config.yaml` the only configuration source, and ADR-0012 R2 stops the start when the file is missing. No other file changes.

I had only the subject of ADR-0006, not its text. Please check that none of its rules takes a key source from an environment variable, a flag, or another file. Because ADR-0006 is accepted, a conflicting rule there would need a replacement, not an edit.

Questions for you:

1. Who owns ADR-0012, and who approves it? The record has placeholders for both.
2. Does "configuration" include credentials (ADR-0012 O1)? I assumed that it does, so a credential in an environment variable has no effect. I also assumed that variables the Go runtime or standard library reads itself, such as `GOMAXPROCS`, are not covered. ADR-0012 cannot be accepted until this is settled.
3. Why did you choose a single file, and did you reject any alternatives? You gave no reason, so I left out Justification and Alternatives considered.
4. What should happen when the file exists but cannot be read or is not valid YAML? You mentioned only a missing file, so the record does not decide this. I suggest that it stops the start too, so that the service never runs on settings the operator did not intend.
5. Does any released version read configuration from another source, or start without the file? If so, I would add the effect on existing installations to the record's Consequences.
