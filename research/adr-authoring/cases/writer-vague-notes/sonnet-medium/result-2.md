### File: docs/adr/0001-retry-failed-policy-calls-then-refuse-with-503.md

````markdown
# Retry a failed policy service call, then refuse the request with 503 and `POLICY_UNAVAILABLE`

## Status

Proposed

## Context

`token-gate` checks the token of each request before policy evaluation. `internal/policyclient` calls the policy
service over HTTP, and `internal/handler` turns the errors of `internal/policyclient` into responses. A call to the
policy service can fail, for example because the service is slow or unreachable, and the code needs one answer for what
happens to the request then.

## Decision

We will retry a failed call to the policy service up to `<retry count>` times, give each attempt 5 seconds, and refuse
the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE` when the first attempt and every retry have failed.

### Terms

- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service.
- **retry**: an attempt after the first one, made for the same request.
- **policy call**: the first attempt for one request, together with its retries.
- **failed attempt**: an attempt that times out, ends in a transport error, or receives an HTTP 5xx response. O2 asks
  whether this extent is right.

### Rules

#### Retries

- **R1** (`internal/policyclient`). After a failed attempt, `internal/policyclient` makes a retry, until the policy call
  has made `<retry count>` retries.
- **R2** (`internal/policyclient`). `internal/policyclient` ends an attempt as a failed attempt when the attempt has not
  received a complete response 5 seconds after it started.

#### Refusal

- **R3** (`internal/policyclient`, `internal/handler`). When the first attempt and every retry of a policy call have
  failed, `internal/policyclient` returns an error, and `internal/handler` answers the request with HTTP status 503 and
  the reason code `POLICY_UNAVAILABLE`.

## Consequences

Negative:

- A request waits up to `<retry count> + 1` attempts of 5 seconds each (R1, R2), plus any pause between attempts, before
  it is refused (R3).
- While the policy service is unavailable, requests that need a policy decision are refused (R3).

## Open points

- **O1.** The meeting notes say "a few times" and give no number. Who decides: the team that owns `token-gate`, with
  the platform team. Answers under consideration: none yet. Affects R1 and the worst-case wait under **Negative**.
- **O2.** The notes say "fails" and do not say which outcomes count. The assumption is a timeout, a transport error,
  or an HTTP 5xx response, with a 4xx response not retried. Who decides: the team that owns `token-gate`. Affects the
  definition of a failed attempt, and so R1 and R3.
- **O3.** The notes do not say where the reason code `POLICY_UNAVAILABLE` appears in the 503 response, such as a body
  field or a header, or whether callers match it. Who decides: the team that owns `token-gate`. Affects R3.
````

### Message to the user

I wrote `docs/adr/0001-retry-failed-policy-calls-then-refuse-with-503.md`. The repository has no records, so I used the default directory, filename pattern, and template. The status is `Proposed` because three open points block acceptance. The platform team's approval doesn't change that. After those points are answered, set `Accepted` and add the Date heading.

Questions:

1. **Retry count (O1).** The notes say "a few times". R1 carries the placeholder `<retry count>`, because I didn't want to invent a number. What is it?
2. **What counts as a failure (O2).** I assumed a timeout, a transport error, or an HTTP 5xx response, and that a 4xx response is not retried. Is that right?
3. **Reason code (O3).** Where does `POLICY_UNAVAILABLE` appear in the 503 response, such as a body field or a header? Does any caller match on it? If one does, it is part of a published interface, and R3 should name the field.
4. **Reasons and alternatives.** The notes give no reasons and no rejected options, so the record has no Justification or Alternatives considered sections. I didn't make any up. If you can say why 5 seconds and why a 503 rather than another response, I'll add them.
5. **Delay between retries.** The notes don't mention one, so I left it as the implementer's choice. If you want a fixed delay or backoff, it needs its own rule.
6. **Participants and approvers.** I left this heading out because the repository has no records that use it. If you want the platform team's approval recorded, tell me where, and I'll add the heading.

I also didn't add a `README.md` guide that maps layers to paths and requires `Implements` and `Defers` trailers on code changes. Adding one commits the team to those trailers, and `AGENTS.md` would need a matching paragraph. Do you want it?
