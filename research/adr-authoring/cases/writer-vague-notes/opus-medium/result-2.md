### File: docs/adr/0001-retry-policy-calls-then-refuse-with-503.md

````markdown
# Retry failed calls to the policy service, then refuse the request with HTTP 503 and `POLICY_UNAVAILABLE`

## Status

Proposed

## Context

token-gate checks the token of each request before policy evaluation. The policy service performs that evaluation,
and `internal/policyclient` calls it over HTTP. `internal/handler` turns the errors of `internal/policyclient` into
responses. A short network fault or a restart of the policy service makes a call fail, even though the next call
would often succeed.

No rule decides how long one call may take, whether a failed call is retried, or what the client of token-gate gets
when the policy service cannot be reached. The platform team approves the decision in this record.

## Decision

We will give each call to the policy service 5 seconds, retry a failed call a fixed number of times, and refuse the
request with HTTP 503 and the reason code `POLICY_UNAVAILABLE` when every attempt has failed.

### Terms

- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service.
- **policy evaluation**: all attempts that `internal/policyclient` makes for one request that token-gate receives.
- **failed attempt**: an attempt that R2 classifies as failed.
- **refuse**: token-gate sends the response itself and does not let the request continue past the policy check.

### Rules

#### Timeout

- **R1** (`policyclient`). `internal/policyclient` ends an attempt that has not received a complete response 5 seconds
  after the attempt starts.

#### Retries

- **R2** (`policyclient`). An attempt is a failed attempt when R1 ends it, when it ends in a transport error before a
  response arrives, or when it receives a response with an HTTP status from 500 to 599. Any other attempt is not a
  failed attempt.
- **R3** (`policyclient`). After a failed attempt, `internal/policyclient` starts another attempt for the same policy
  evaluation, until the policy evaluation has made `<retry count>` retries, which is `<retry count>` + 1 attempts in
  all. After an attempt that is not a failed attempt, `internal/policyclient` starts no further attempt for that policy
  evaluation.

#### Refusal

- **R4** (`policyclient`, `handler`). When every attempt of a policy evaluation is a failed attempt, token-gate refuses
  the request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Wait a short time between attempts, with jitter, so that the retries of many requests don't reach
a recovering policy service at the same moment. Let `internal/policyclient` return a distinct error type once the
attempts are used up, and let `internal/handler` map that type to the response of R4. A test server that stalls,
closes the connection, or returns a 5xx status exercises each branch of R2.

### Justification

A retry hides a short fault of the policy service from the client of token-gate (R2, R3). The fixed count bounds the
extra load that retries add to a policy service that is already failing (R3). The timeout bounds how long one attempt
holds a request open, so a stalled policy service can't block a request indefinitely (R1). Responses other than
transport errors and 5xx statuses are answers from the policy service, and repeating the attempt would return the same
answer (R2).

HTTP 503 tells the client that the failure is on the server side and temporary, so the client can retry later. The
reason code `POLICY_UNAVAILABLE` lets the client tell this refusal apart from a refusal for an invalid token (R4).

### Alternatives considered

- **A1. Let the request through when the policy service cannot be reached.** Rejected by R4: token-gate would allow
  requests that no policy evaluation has checked.
- **A2. Refuse the request after the first failed attempt.** Rejected by R3: a short fault of the policy service would
  reach every client as a 503.
- **A3. Map the failure to HTTP 500 or 502.** Rejected by R4: neither status tells the client that the failure is
  temporary, and a 500 does not separate an unreachable policy service from a fault in token-gate.

## Consequences

Positive:

- A client can retry on HTTP 503 with the reason code `POLICY_UNAVAILABLE` without parsing an error message (R4).

Negative:

- A request can wait up to (`<retry count>` + 1) × 5 seconds, plus the waits between attempts, before token-gate
  refuses it (R1, R3). In return, a short fault of the policy service does not reach the client. A client whose own
  deadline is shorter than that time gives up before the refusal arrives. I propose to revisit R1 and R3 if the
  latency of refused requests exceeds the deadlines of the clients.
- While the policy service is down, each request sends `<retry count>` + 1 attempts to it instead of one (R3).

## Open points

- **O1.** How many retries does a policy evaluation make (R3)? The meeting notes say "a few". The team decides, with
  the approval of the platform team.
- **O2.** Which attempts count as failed (R2)? R2 assumes a timeout, a transport error, and an HTTP status from 500 to
  599. The answers under consideration are that assumption, that assumption with HTTP 429 added, and timeouts and
  transport errors alone. The team decides, with the approval of the platform team.
- **O3.** Does the 5-second limit apply to each attempt or to the whole policy evaluation (R1, and the worst case under
  Negative)? R1 assumes each attempt, following the meeting notes' "each call". The team decides.
````

### Message to the user

I wrote the record as ADR-0001 in `docs/adr/`, because the repository has no records yet. It stays `Proposed` even though the platform team approves the decision: open points O1–O3 block acceptance. Please answer these:

1. **Retry count (O1):** the notes only say "a few", so R3 has the placeholder `<retry count>`. How many retries should there be?
2. **What counts as a failure (O2):** I assumed that a timeout, a transport error, or an HTTP 5xx from the policy service triggers a retry, and that any other response does not. Is that right? Should HTTP 429 also trigger a retry?
3. **Scope of the timeout (O3):** I read "each call times out after 5 seconds" as a limit on each attempt, not on the whole series of retries. Is that right? Under that reading, a request can wait (`<retry count>` + 1) × 5 seconds before it gets the 503.

Other points:

- **Reasons:** the meeting notes record the decision but give no reasons. I based the Justification and the alternatives on what HTTP 503 means and on what each rule prevents. If the team had other reasons, or rejected other options, tell me and I'll add them.
- **Wait between retries:** the notes say nothing about it, so the record leaves it to the implementer and only recommends a short wait with jitter. If the team wants a fixed backoff, that becomes a rule.
- **Field for the reason code:** I didn't know which response field carries the reason code, so R4 only names the value `POLICY_UNAVAILABLE`.
- **Reading guide:** the repository has no guide to its records. Do you want me to add one in `docs/adr/README.md`, with a note in the agent instructions? This would commit the team to a process. Every change to code under the paths the guide maps would end its commit message and pull request description with `Implements:` and `Defers:` trailers that name the rules it brings or postpones.
