## Request 1

### File: docs/adr/0012-policy-store-unavailable-answers-503.md

````markdown
# Answer HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE` where the policy store is unreachable

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <GitHub account>: approves R1.

### Related ADRs

- [ADR-0010: Refuse every request that policy evaluation does not allow](0010-refuse-what-policy-denies.md)

## Context

Policy evaluation reads its policies from a policy store over the network. While the store cannot be reached, policy
evaluation has no policies to evaluate a request against.

## Decision

We will answer a request with HTTP 503 and the reason code `POLICY_STORE_UNAVAILABLE`, instead of evaluating the policy,
where the policy store is unreachable.

### Terms

- **policy store**: the network service from which policy evaluation reads its policies.
- **unreachable**: the policy store is unreachable for a read of policies when the connection to it cannot be opened,
  when the connection breaks during the read, or when no reply arrives within `<store read timeout>`.

### Rules

#### Unreachable policy store

- **R1** (`policy`, `api`). Where the policy store is unreachable when policy evaluation reads the policies for a
  request with a verified token, the service answers that request with HTTP 503 and the reason code
  `POLICY_STORE_UNAVAILABLE`, and policy evaluation does not evaluate the request.

### Justification

A client that branches on the cause of a refusal would read `POLICY_DENIED` as a decision about the subject, although no
policy was evaluated. The 503 tells the client that the service could not decide (R1). R1 therefore takes the place of
the refusal of a request that policy evaluation does not allow (ADR-0010 R3) in this case.

### Alternatives considered

- **A1. Answer HTTP 403 with `POLICY_DENIED` where the policy store is unreachable.** Rejected by R1: the response
  reports a denial that no policy made.

## Consequences

Negative:

- While the policy store is unreachable, a request that would be denied gets HTTP 503 and not HTTP 403, so a client
  cannot learn from the response whether the policy would have allowed it (R1).

## Open points

- **O1.** What counts as unreachable: the value of `<store read timeout>`, and whether a reply from the policy store
  with an error status counts. The rule assumes that only a failed connection and a timeout count. The owner decides.
  Affects R1.
- **O2.** Whether policy evaluation may evaluate a request with policies it read before the outage. R1 assumes it may
  not. The owner decides. Affects R1.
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

- [ADR-0012: Answer HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE` where the policy store is unreachable](0012-policy-store-unavailable-answers-503.md):
  its R1 limits R3 where the policy store is unreachable.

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
  `POLICY_DENIED`. Exception: while ADR-0012 R1, on an unreachable policy store, binds the change, this rule does not
  apply to a request that ADR-0012 R1 covers.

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

- [ADR-0012: Answer HTTP 503 with the reason code `POLICY_STORE_UNAVAILABLE` where the policy store is unreachable](0012-policy-store-unavailable-answers-503.md):
  its R1 limits R2 where the policy store is unreachable.

## Context

Clients of the service branch on the cause of a refusal, and the HTTP status alone does not tell an expired token from
a denied policy.

## Decision

We will name the cause of every error response in a reason code from a closed list.

### Rules

#### Error responses

- **R1** (`api`). Every response with an HTTP status of 400 or higher has a JSON body with the field `reason`.
- **R2** (`api`). The value of `reason` is one of `TOKEN_EXPIRED`, `TOKEN_KID_MISSING`, and `POLICY_DENIED`. Exception:
  while ADR-0012 R1, on an unreachable policy store, binds the change, the value of `reason` in a response that
  ADR-0012 R1 covers is the reason code that rule names.

### Justification

A closed list lets a client handle every cause it can receive (R2).
````

### Message to the user

I added ADR-0012 as `Proposed` and edited two other `Proposed` records, because their rules contradict the new one:

- **ADR-0010 R3:** it requires 403 `POLICY_DENIED` for a request that policy evaluation does not allow. I added an exception that points at ADR-0012 R1, so the 503 wins. The title and Decision sentence stay true.
- **ADR-0011 R2:** its closed list of reason codes lacks `POLICY_STORE_UNAVAILABLE`. I added the same kind of exception. I also changed "from one closed list" to "from a closed list" in its Decision sentence, because the list now spans two records.
- Both records gained a **Related ADRs** line that links ADR-0012.

All three records are `Proposed`, so none binds a change yet. Each exception holds only while ADR-0012 R1 binds. If ADR-0010 or ADR-0011 is accepted first, accept ADR-0012 in the same pull request. Otherwise the 403 and the closed list bind alone.

Questions:

1. Who is the owner of ADR-0012, and who approves R1? I left placeholders in the metadata.
2. What counts as "unreachable"? I wrote `<store read timeout>` as a visible placeholder and did not invent a value (O1). I assumed that an error reply from the store does not count.
3. May policy evaluation use policies it read before the outage (O2)? I assumed it may not, as "instead of evaluating the policy" says.

The record has no **Confirmation** section, because no check exists yet. Code that implements R1 must end its commit message and pull request description with `Implements: ADR-0012 R1`.

## Request 2

### File: docs/adr/0012-read-configuration-only-from-config-file.md

````markdown
# Read the configuration only from `/etc/token-gate/config.yaml` and stop the start where the file is missing

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <GitHub account>: approves R1 and R2.

## Context

The service takes the values of its settings at start. An operator who has to find where a running service got a value
needs one place to look.

## Decision

We will read the configuration of the service only from `/etc/token-gate/config.yaml`, and we will stop the start where
that file is missing.

### Terms

- **configuration source**: a place outside the code of the service from which the service takes the value of a
  setting. A file, an environment variable, a command-line flag, and a network service are configuration sources.
- **stops the start**: the process exits before it serves a request. A loader meets this by returning an error.

### Rules

#### Source of the configuration

- **R1** (`config`). The service takes the value of a setting from `/etc/token-gate/config.yaml` and from no other
  configuration source.
- **R2** (`config`). Where no file exists at `/etc/token-gate/config.yaml`, the service stops the start.

### Justification

One fixed path gives an operator one file to read for the settings of a running service (R1). A service that starts
without that file would run on values that nobody wrote down (R2).

### Alternatives considered

- **A1. Let an environment variable or a command-line flag override a value from the file, or name another path.**
  Rejected by R1: a setting would then have more than one place to take its value from.
- **A2. Start on built-in defaults where the file is missing.** Rejected by R2.

## Consequences

Negative:

- Every deployment, test run, and local run needs the file at `/etc/token-gate/config.yaml` (R1, R2).

## Open points

- **O1.** Whether a setting that the file omits takes a default from the code. The rules assume that it does, because
  the definition of a configuration source excludes the code. The owner decides. Affects R1.
- **O2.** Whether a file that exists at the path but cannot be read also stops the start. R2 covers only a missing file,
  so this case gets `Cannot tell`. The owner decides. Affects R2.
- **O3.** Whether an existing installation that sets values through an environment variable or a flag needs a rule for
  what it gets on upgrade. The owner decides. Affects R1.
````

### Message to the user

I added ADR-0012 as `Proposed`. It has two rules: R1 names the file as the only configuration source, and R2 stops the start where the file is missing. Both are tagged `config`, which maps to `internal/config`.

I could not check ADR-0006 (`Accepted`, key sources for token signatures), because I only know its topic. If one of its rules takes a key-source setting from an environment variable or another file, R1 contradicts it. In that case ADR-0006 needs an exception that points at ADR-0012 R1, or a replacement. ADR-0006 is accepted, so it cannot be edited for this. Please check its rules.

I found no conflict with ADR-0010 or ADR-0011.

Questions:

1. Who is the owner of ADR-0012, and who approves R1 and R2? I left placeholders in the metadata.
2. Does the service read settings from an environment variable or a flag today? If it does, an upgrade changes what existing installations get, and the record needs a rule for that (O3).
3. May a setting that the file omits take a default from the code (O1)? May a file that exists but cannot be read also stop the start (O2)? I assumed yes to the first and left the second to the owner.

You gave no reason, so I wrote the Justification and A1 and A2 from the request alone. Please correct them. Code that implements R1 or R2 must end its commit message and pull request description with `Implements: ADR-0012 R1, R2`.
