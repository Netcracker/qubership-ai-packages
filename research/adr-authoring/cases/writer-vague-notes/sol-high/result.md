### File: docs/adr/0001-handle-policy-service-failures.md

````markdown
# Retry failed policy service calls and refuse requests when retries are exhausted

## Status

Proposed

## Context

Token Gate checks the token of each request before policy evaluation. Policy evaluation depends on an HTTP call to the policy service, which can experience temporary or prolonged failures.

The platform team approved the approach at the meeting.

## Decision

We will retry failed policy service calls with a timeout for each attempt and refuse requests when all attempts fail.

### Terms

- **Attempt**: a single HTTP call to the policy service for a policy evaluation.
- **Retry**: an additional attempt following a failed attempt for the same policy evaluation.
- **Failed attempt**: an attempt that ends without a valid policy evaluation result, including a timeout.

### Rules

#### Policy service calls

- **R1** (`policyclient`). When an attempt fails, the policy client retries until an attempt succeeds or `<retry count>` retries have failed.
- **R2** (`policyclient`). The policy client applies a timeout of 5 seconds to each attempt, including the initial attempt and every retry.

#### Request refusal

- **R3** (`handler`). When the initial attempt and all retries fail, the handler refuses the incoming request with HTTP 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. A per-attempt context with a timeout can implement R2 in `internal/policyclient`. A distinct error for exhausted retries can let `internal/handler` produce the response required by R3.

### Justification

Retries allow policy evaluation to recover from temporary service failures (R1). A timeout limits how long each attempt can wait for the policy service (R2). Refusing the request after exhausting retries preserves policy enforcement when the policy service is unavailable (R3).

### Alternatives considered

The following alternatives illustrate the trade-offs implied by the decision.

- **A1. Refuse the request after the first failed attempt.** A temporary failure could cause an avoidable request refusal (R1).
- **A2. Permit the request when policy evaluation is unavailable.** This could grant access without a policy evaluation result (R3).

## Consequences

Negative:

- Retries increase request latency during policy service failures in exchange for a chance to recover.
- Retries can increase load on the policy service during an outage.
- Requests with valid tokens can be refused during a prolonged policy service outage to preserve policy enforcement.

## Open points

- **O1.** The platform team must determine the exact number of retries after the initial failed attempt (R1, R3).
- **O2.** The platform team must confirm which HTTP error responses qualify as failed attempts. The draft assumes that every attempt ending without a valid policy evaluation result qualifies (R1, R3).
````

### Message to the user

ADR-0001 remains `Proposed` despite the platform team's approval of the approach, pending two decisions.

1. How many retries should follow the initial failed attempt?
2. Should retries cover all failures to obtain a valid policy evaluation result, or only specific failures such as timeouts, connection errors, and HTTP 5xx responses?

Would you also like to establish an ADR reading guide? This would require every code change under the covered paths to include `Implements` and `Defers` trailers, as applicable, in its commit message and pull request description.
