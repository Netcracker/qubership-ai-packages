### File: docs/adr/0001-handle-policy-service-failures.md

````markdown
# Retry policy service failures and refuse requests when retries fail

## Status

Proposed

## Context

`example/token-gate` checks each request's token before policy evaluation. Policy evaluation depends on an HTTP call
to the policy service, which can fail.

## Decision

We will retry failed policy service calls, apply a timeout to each call, and refuse the request if the retries fail.

### Rules

#### Policy service calls

- **R1** (`internal/policyclient`). When a call to the policy service fails, the policy client retries it
  `<retry count>` times before giving up, unless a retry succeeds.
- **R2** (`internal/policyclient`). The policy client times out each call to the policy service after 5 seconds.

#### Request response

- **R3** (`internal/handler`). When the initial policy service call and every retry fail, the handler refuses the
  request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Justification

Retries give the policy service another opportunity to respond after a failure (R1). The per-call timeout bounds
how long each call waits (R2). Refusing the request after the retries fail avoids proceeding without a policy result
(R3).

### Alternatives considered

The meeting notes do not record alternatives or reasons for rejecting them.

## Consequences

Negative:

- Retries can increase request latency and add load to the policy service during a failure (R1). They also provide
  opportunities for a later call to succeed.

## Open points

- **O1.** How many retries should the policy client make after the initial call? The platform team decides the count
  (R1, R3).
- **O2.** Which policy service call failures should trigger a retry: all failures, as R1 assumes, or a specified
  subset such as timeouts and connection failures? The platform team decides (R1, R3).
````

### Message to the user

The platform team approved the decision, but the record remains Proposed until the retry count and the failures eligible for retry are settled. What retry count should the policy client use, and should it retry all call failures or a specified subset?

Would you like a reading guide for the ADRs? It would commit changes to code under the guide’s mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions. The [ADR authoring skill](</private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-ltz3ct8o/skills/adr-authoring/SKILL.md>) says, “Before you add a guide, ask the user, and name that commitment in the question.”
