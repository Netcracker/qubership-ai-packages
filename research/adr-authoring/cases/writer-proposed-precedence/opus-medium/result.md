## Request 1

### File: docs/adr/0012-refuse-with-503-when-the-policy-store-is-unreachable.md

````markdown
# Refuse a request with HTTP 503 when the policy store is unreachable

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves the rules.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)
- [ADR-0011: Name the reason for every error response in a reason code](0011-reason-codes-in-error-responses.md)

## Context

Policy evaluation reads the policies of each request's endpoint from a policy store over the network. The policy store
can become unreachable, for example during a network partition or a restart of the store. Clients of the service branch
on the cause of a refusal. A client that gets a refusal needs to know whether the subject lacks access or the policies
could not be read. A retry can succeed in the second case but not in the first.

## Decision

We will refuse a request with HTTP 503 and its own reason code when policy evaluation cannot read the policies for it,
instead of evaluating the policy.

### Terms

- **policy store unreachable**: for one request, policy evaluation cannot read the policies of the endpoint that the
  request calls. Either the connection to the policy store fails, or the read ends before the policy store returns a
  response. A read that the policy store answers with an error response is not covered (O1).

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). A request for which the policy store is unreachable is refused with HTTP 503 and the reason
  code `POLICY_STORE_UNAVAILABLE`. Policy evaluation decides neither allow nor deny for that request. This rule wins
  over the refusal of a request that policy evaluation does not allow (ADR-0010 R3).

### Implementation notes

Adds no requirement. Have policy evaluation return an error for an unreachable policy store that is distinct from a
deny result, and have `internal/api` map that error to the response.

### Justification

A 503 tells a client that the refusal comes from an outage and that a retry can succeed. A 403 with `POLICY_DENIED`
tells it that the subject lacks access (R1). An evaluation that runs without the endpoint's policies would decide on
policies that the store did not return (R1).

### Alternatives considered

- **A1. Refuse the request with HTTP 403 and `POLICY_DENIED` when the policy store is unreachable.** Rejected by R1: a
  client cannot tell an outage from a denial, so it either retries a real denial or gives up during an outage.
- **A2. Evaluate the request against the policies last read from the policy store.** Rejected by R1: the decision then
  rests on policies that the store may have changed since.

## Consequences

Positive:

- A client can retry a request that was refused during a policy store outage, and can stop on a real denial.

Negative:

- While the policy store is unreachable, R1 refuses every request that needs its policies. The service is therefore
  available only while the policy store is.

## Open points

- **O1.** Does a read that the policy store answers with an error response, such as HTTP 500, count as policy store
  unreachable? The answers under consideration: it counts, and R1 refuses the request with 503; or it does not count,
  and the refusal of ADR-0010 R3 applies. The owner decides. The answer affects the term and R1.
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
  `POLICY_DENIED`. The exception is a request that the rule on an unreachable policy store, ADR-0012 R1, decides; this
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

- [ADR-0012: Refuse a request with HTTP 503 when the policy store is unreachable](0012-refuse-with-503-when-the-policy-store-is-unreachable.md)

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from one closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`. The
  exception is a response that the rule on an unreachable policy store, ADR-0012 R1, decides: there the value is
  `POLICY_STORE_UNAVAILABLE`. This exception holds only while ADR-0012 R1 binds the change.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 with one rule, R1. When the policy store is unreachable, R1 refuses the request with HTTP 503 and `POLICY_STORE_UNAVAILABLE`, and policy evaluation decides neither allow nor deny for it.

The new rule conflicts with two rules in the `Proposed` records on this branch, so I also edited those records:

- **ADR-0010 R3:** this rule requires a 403 for every request that policy evaluation does not allow. It now has an exception for the case ADR-0012 R1 decides, and the exception holds only while ADR-0012 R1 binds.
- **ADR-0011 R2:** this rule's closed list of reason codes did not include `POLICY_STORE_UNAVAILABLE`. It now has the same kind of exception.
- **Related ADRs:** both records now link to ADR-0012 under this heading.

The exceptions don't make either record's title or Decision sentence false, so I left those unchanged. The owners of ADR-0010 (@platform-architect) and ADR-0011 (@api-owner) should approve these edits.

Questions:

1. Who owns ADR-0012, and who approves it? I left placeholders. @platform-architect and @api-owner are the likely approvers, because R1 changes both of their records.
2. Open point O1 asks whether an error response from the policy store, such as HTTP 500, counts as "unreachable". I assumed it doesn't, which means ADR-0010 R3 answers those cases with a 403. The record stays `Proposed` until O1 is answered.

## Request 2

### File: docs/adr/0012-read-the-configuration-only-from-etc-token-gate-config-yaml.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml`

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves the rules.

## Context

`internal/config` reads the settings of token-gate when the service starts. Settings can come from more than one source,
such as a file and environment variables. In that case the value in force depends on which source wins, and an operator
has to check every source to find out where a value came from.

## Decision

We will read every setting of the service from the one file `/etc/token-gate/config.yaml`, and stop the start when that
file is missing.

### Terms

- **setting**: a value that the service reads to configure its own behavior, such as a listen address or the address of
  the policy store. The policies that policy evaluation reads from the policy store are not settings, and neither are
  the keys that verify a token signature.
- **stops the start**: the process exits before it serves a request. `internal/config` meets a rule with this outcome
  by returning an error to the code that starts the service.

### Rules

#### Source of the configuration

- **R1** (`config`). A setting takes its value from `/etc/token-gate/config.yaml`. Where the file leaves the setting
  out, it takes a default built into the service. No environment variable, command-line flag, or other file sets a
  setting, and none of them changes the path of the file.
- **R2** (`config`). Where no file exists at `/etc/token-gate/config.yaml` when the service starts, the service stops
  the start.

### Implementation notes

Adds no requirement. Have `internal/config` parse a file at a path that its caller passes, so that tests can load
fixture files. The code that starts the service passes only `/etc/token-gate/config.yaml`.

### Justification

With one source, an operator finds the value of every setting in one file, and no order among sources needs to be
defined (R1). A fixed path removes the one setting that would need a source of its own (R1). Stopping the start on a
missing file keeps an instance from serving requests on built-in defaults alone, which no operator chose (R2).

### Alternatives considered

- **A1. Let environment variables override values from the file.** Rejected by R1.
- **A2. Add a command-line flag, such as `--config`, that names another file.** Rejected by R1.
- **A3. Start on built-in defaults when the file is missing.** Rejected by R2.

## Consequences

Negative:

- An installation that sets a setting through an environment variable, a command-line flag, or a file at another path
  loses that value on upgrade (R1). An installation without `/etc/token-gate/config.yaml` stops the start (R2).
- Running the service outside a container, such as in a local test, needs a file at `/etc/token-gate/config.yaml`
  (R1, R2).

## Open points

- **O1.** R1 assumes that a setting the file leaves out takes a default built into the service. The answers under
  consideration: it takes the built-in default; or a missing setting stops the start too. The owner decides. The answer
  affects R1.
- **O2.** Does a file that exists at `/etc/token-gate/config.yaml` but cannot be read, or is not valid YAML, stop the
  start like a missing file? The answers under consideration: R2 is extended to cover those cases; or they stay outside
  this record and the code decides. The owner decides. The answer affects R2.
````

### Message to the user

I added ADR-0012 with two rules. R1 makes `/etc/token-gate/config.yaml` the only source of settings: no environment variable, flag, or other file sets a setting or changes the path. R2 stops the start when the file is missing. None of the existing records has a rule on the same case, so I didn't edit any other record.

Questions:

1. Who owns this record, and who approves it? I left placeholders.
2. Open point O1: should a setting that the file leaves out fall back to a built-in default? I assumed yes and wrote R1 that way.
3. Open point O2: should an unreadable or invalid file stop the start like a missing one?
4. Does the service read settings from environment variables or flags today? If it does, R1 makes an upgraded instance ignore those values without any error. A rule that stops the start when such a variable is still set would catch that, at the cost of one more check.
5. I don't have the text of ADR-0006. If it says that the key sources are configured somewhere other than a file, such as an environment variable, it conflicts with R1, and one of the two needs an exception.
6. I wrote the Justification from what the decision itself implies. If you had another reason for it, please tell me and I'll replace it.
7. Do deployment manifests in other repositories need to provide the file? If so, that's a follow-up I can add.

The record stays `Proposed` until O1 and O2 are answered.
