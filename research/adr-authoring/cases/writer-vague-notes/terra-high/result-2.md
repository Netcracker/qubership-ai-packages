### File: docs/adr/0001-tool-for-password-management.md

````markdown
# Retry failed policy service calls and refuse requests when retries fail

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Platform team: approves the policy service failure decision. Account: TBD.

## Context

`example/token-gate` checks each request's token before policy evaluation. The policy client calls the policy service over HTTP, and the handler turns client errors into responses.

A policy service call can fail before the service returns a policy decision.

## Decision

We will retry failed policy service calls, apply a timeout to each call, and refuse the request if all retries fail.

### Terms

- **Policy service call**: one HTTP attempt to obtain a policy decision, including an initial attempt or a retry.
- **Retry**: a policy service call made after a failed call for the same request.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a policy service call fails, the policy client makes up to `<retry count>` retries for the same request before giving up.
- **R2** (`internal/policyclient`). Each policy service call times out after 5 seconds.

#### Exhausted retries

- **R3** (`internal/policyclient`, `internal/handler`). When the initial policy service call and all retries for a request fail, the handler refuses the request with HTTP 503 and reason code `POLICY_UNAVAILABLE`.

### Justification

Retries give a failed policy service call another opportunity to succeed (R1). The timeout limits the wait for each call (R2). Refusing the request communicates that policy evaluation is unavailable (R3).

### Alternatives considered

- **A1. Refuse the request after the first failed policy service call.** Rejected by R1: this gives a transient failure no opportunity to recover.
- **A2. Allow the request when policy service calls fail.** Rejected by R3: this would allow the request without a policy decision.

## Consequences

Negative:

- Retries can increase request latency and add load to the policy service (R1, R2).
- A policy service outage can prevent requests from proceeding (R3).

## Open points

- **O1.** How many retries should follow the initial failed call? The platform team decides the count. The meeting notes say only “a few.” This affects R1 and R3.
- **O2.** Which failures should trigger a retry: every failed call, including HTTP error responses, or only selected failures? R1 assumes every failed call. The platform team decides; this affects R1 and R3.
````

### Message to the user

The record remains proposed until the open points are resolved.

- What retry count should follow the initial failed call?
- Should retries cover every failed call, including HTTP error responses, or only selected failures? If selected, which failures?
- Who owns the record, and what are the owner’s GitHub account and the platform team’s account?
- Should the repository add an ADR reading guide? It would commit changes to the code paths it maps to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
