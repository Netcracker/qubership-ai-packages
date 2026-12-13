### File: docs/adr/0001-retry-policy-calls-then-refuse-with-503.md

````markdown
# Retry a failed policy service call, then refuse the request with 503 and `POLICY_UNAVAILABLE`

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Platform team: approves R1 to R3.

## Context

token-gate checks the token of each request before policy evaluation. For the evaluation, `internal/policyclient` calls
the policy service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. The
policy service can be slow or unreachable. A request has to leave token-gate with a defined result in those cases.

## Decision

We will retry a failed call to the policy service, give each attempt 5 seconds, and refuse the request with HTTP 503 and
the reason code `POLICY_UNAVAILABLE` when every attempt has failed.

### Terms

- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service.
- **policy call**: the attempts that `internal/policyclient` makes to get one policy decision for one request.
- **retry**: an attempt of a policy call other than its first.
- **failed attempt**: an attempt that ends without an HTTP response, including an attempt that R1 abandons. O2 asks
  whether a response with an error status is also a failed attempt.

### Rules

#### Policy call

- **R1** (`policyclient`). An attempt that has no complete HTTP response 5 seconds after it was sent is abandoned and
  counts as a failed attempt.
- **R2** (`policyclient`). After a failed attempt, `internal/policyclient` makes another attempt of the same policy
  call, up to `<retry count>` retries per policy call.
- **R3** (`handler`). When every attempt of a policy call has failed, `internal/handler` refuses the request with HTTP
  status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. `internal/policyclient` returns an error once the last attempt has failed, and `internal/handler`
maps that error to the response that R3 requires.

### Justification

A limit on each attempt keeps one unresponsive policy service from holding a request indefinitely (R1). A retry gives a
brief failure of the policy service or the network a chance to pass without a refused request (R2). Status 503 with a
fixed reason code tells the caller that the refusal comes from an unavailable dependency and not from its token or its
request (R3).

## Consequences

Negative:

- A request whose policy call fails on every attempt waits up to (`<retry count>` + 1) × 5 seconds before it gets the
  503 response (R1, R2).
- While the policy service is unavailable, every request is refused (R3).

## Open points

- **O1.** The meeting notes say "a few times" and give no number. Which value does `<retry count>` take in R2? The
  platform team decides. It affects R2 and the worst-case wait under **Negative**.
- **O2.** Does a response with an error status, such as 500 or 503, count as a failed attempt and get retried? The
  answers are "yes, for 5xx statuses only", "yes, for every non-2xx status", and "no, only a missing response counts".
  The platform team decides. It affects the **failed attempt** term, R2, and R3. The record assumes the third answer.
````

### Message to the user

I wrote the record as `Proposed`. Two open points block `Accepted`, and so does the unset owner.

Questions:

1. **Who owns the record?** The notes say this isn't settled, so the Owner heading holds the placeholder `<owner>`. Give me a GitHub account and I will fill it in. The platform team is listed as approver for R1 to R3. If you have an account for that team, I will add it.
2. **O1: how many retries?** The notes say "a few times". I did not invent a number, so R2 holds `<retry count>`.
3. **O2: does an error status count as a failed attempt?** The notes say "the call fails" and don't say whether a 5xx response counts. I assumed only a missing response counts (no response, transport error, or the 5-second timeout). Tell me if error statuses should be retried too.
4. **Do you want a reading guide?** The repository has no records yet, so I did not add a `docs/adr/README.md`. A guide would commit the team to ending every commit message and pull request description with the `Implements` and `Defers` trailers for code under the paths it maps. I would then also add a paragraph to `AGENTS.md`. Should I add it? The two rules use the layer names `policyclient` and `handler` until a guide maps them to paths.

Things you should know:

- The notes give decisions but no reasons. The Justification is my inference from the rules, so please check it.
- The notes list no alternatives, so the record has no **Alternatives considered** section.
- **Confirmation** is left out because no test for these rules exists yet. Tests for R1 to R3 can add entries when they land.
- The notes don't say how long to wait between retries, so that is the implementer's choice.
