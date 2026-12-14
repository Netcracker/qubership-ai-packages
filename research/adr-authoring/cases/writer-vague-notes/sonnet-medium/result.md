### File: docs/adr/0001-retry-policy-service-calls-then-refuse-with-503.md

````markdown
# Retry failed calls to the policy service, then refuse the request with 503 POLICY_UNAVAILABLE

## Status

Proposed

### Owner

TBD (see O1)

### Participants and approvers

- Platform team, `<account>`: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. Policy evaluation is a call over HTTP to the
policy service, made by `internal/policyclient`. `internal/handler` turns the errors of `internal/policyclient` into
responses. Before this record, no decision fixed how long a call may take, how often a failed call is repeated, or what
a client receives when the policy service stays unreachable.

## Decision

We will repeat a failed call to the policy service up to `<retry count>` times, with a timeout of 5 seconds for each
call, and we will refuse the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE` when every call has failed.

### Terms

- **attempt**: one HTTP call from `internal/policyclient` to the policy service for one request.
- **failed attempt**: an attempt that ends in a transport error, in an HTTP 5xx response, or in the timeout of R1. O3
  asks whether this extent is the intended one.
- **retry**: an attempt made after a failed attempt for the same request. The first attempt is not a retry.
- **exhausted**: the state of a request after its first attempt and `<retry count>` retries have all failed.

### Rules

#### Calls to the policy service

- **R1** (`internal/policyclient`). Each attempt times out after 5 seconds (5000 ms), and an attempt that times out is a
  failed attempt.
- **R2** (`internal/policyclient`). After a failed attempt, `internal/policyclient` makes a retry, until the request has
  had `<retry count>` retries. When the attempt after that also fails, `internal/policyclient` returns an error that
  marks the request as exhausted.

#### Responses

- **R3** (`internal/handler`). When `internal/policyclient` returns the error of R2 that marks a request as exhausted,
  `internal/handler` refuses the request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give the exhausted error of R2 its own type or sentinel value, so that `internal/handler` can
separate it from other errors of `internal/policyclient` with `errors.Is` or `errors.As`. The meeting notes fix no delay
between retries, so the implementation may choose one.

### Justification

The notes give no reasons for this decision. O5 asks for them.

## Consequences

Negative:

- A request that meets an unreachable policy service waits up to `(1 + <retry count>) * 5` seconds before the client
  receives the 503 of R3, plus any delay the implementation puts between retries (R1, R2).

## Open points

- **O1.** Who owns this record is not settled. The platform team decides. It affects the Owner field and no rule.
- **O2.** The meeting notes say "a few times" and give no number. The platform team decides the `<retry count>`.
  Answers under consideration: none yet. It affects R2, R3, and the Negative consequence.
- **O3.** The notes do not say which failures of a call are retried. This record assumes a transport error, an HTTP 5xx
  response, and a timeout, and assumes that an HTTP 4xx response is not retried. The platform team confirms or corrects
  the extent of **failed attempt**. It affects R1 and R2.
- **O4.** The notes do not say where the reason code `POLICY_UNAVAILABLE` appears in the 503 response, such as a body
  field or a header. The platform team decides. It affects R3.
- **O5.** The notes record no reasons and no rejected alternatives. The platform team supplies them for
  **Justification** and **Alternatives considered**.
````

### Message to the user

I wrote the record as `Proposed`. It cannot be `Accepted` while O1 to O5 are open. The repository has no records, so I used `docs/adr/` and the full template.

Questions for you:

1. **Owner (O1).** Which GitHub account owns the record? The Owner field says `TBD`. The platform team's account is also a placeholder under approvers.
2. **Retry count (O2).** The notes say "a few times". I did not invent a number, so R2 and R3 carry `<retry count>`.
3. **Failed attempt (O3).** I assumed a transport error, an HTTP 5xx response, or a timeout is retried, and that a 4xx response is not. Is that right?
4. **Reason code location (O4).** Where does `POLICY_UNAVAILABLE` appear in the 503 response (a body field, a header, or something else)?
5. **Reasons and alternatives (O5).** The notes give none, so Justification says so and Alternatives considered is left out. What were the reasons, and what did the team reject?

The notes do not mention a delay between retries. I left it to the implementer and said so in Implementation notes. If the team decided on one, tell me and I will add a rule.

I did not add a reading guide (a `README.md` beside the records), an `AGENTS.md` paragraph, or `Implements` and `Defers` trailers. The guide commits the team to ending every commit message and pull request description for code under the mapped paths with those trailers. Do you want it? If so, I would map `internal/policyclient` and `internal/handler` to layers. Until then the rules use the package paths as layer tags, and the record lists no checks under Confirmation because none exist yet.
