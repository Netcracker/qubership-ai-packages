### File: docs/adr/0001-retry-failed-policy-service-calls.md

````markdown
# Retry failed calls to the policy service, and refuse the request with 503 `POLICY_UNAVAILABLE` when every retry fails

## Status

Proposed

### Owner

`<owner>`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R3.

## Context

token-gate is a Go service that checks the token of each request before policy evaluation. Policy evaluation runs in
the policy service, which `internal/policyclient` calls over HTTP. `internal/handler` turns the errors that
`internal/policyclient` returns into responses to the client.

A call to the policy service can fail. The connection can be refused or reset, the policy service can return a server
error, or no response can arrive at all. token-gate cannot finish checking a request without a policy decision, so
each of these failures decides what the client receives.

## Decision

We will retry a failed call to the policy service a fixed number of times, end each call after 5 seconds, and refuse
the request with HTTP 503 and the reason code `POLICY_UNAVAILABLE` when every attempt has failed.

### Terms

- **attempt**: one HTTP request that `internal/policyclient` sends to the policy service for one incoming request. The
  first request and each retry are attempts.
- **failed attempt**: an attempt that ends in one of these ways: R1 ends it, an error occurs before a response arrives
  (such as a refused or reset connection), or the policy service returns a 5xx status. An attempt that receives any
  other status is not a failed attempt. This includes a response that carries a deny decision.

### Rules

#### Calls to the policy service

- **R1** (`policyclient`). `internal/policyclient` ends an attempt that has not received the full response 5 seconds
  after the attempt started.
- **R2** (`policyclient`). `internal/policyclient` makes a further attempt after each failed attempt, and only after a
  failed attempt, up to `<retry count>` retries. One incoming request gets at most `<retry count>` + 1 attempts.

#### Response when the policy service is unavailable

- **R3** (`policyclient`, `handler`). When every attempt for an incoming request is a failed attempt, token-gate refuses
  the request with HTTP status 503 and the reason code `POLICY_UNAVAILABLE`.

### Implementation notes

Adds no requirement. Give each attempt its own `context.WithTimeout` of 5 seconds, derived from the context of the
incoming request, rather than one deadline shared by all attempts. Wait briefly between attempts, with jitter, so that
several instances of token-gate do not retry in step. Let `internal/policyclient` return one sentinel error, wrapped
with the error of the last attempt, once the retries are used up. `internal/handler` can then match it with
`errors.Is` and map it to the response that R3 requires.

### Justification

Many failures of a call to the policy service are short, such as a reset connection or a restarting instance, and a
later attempt succeeds. A retry turns those failures into a normal answer for the client (R2). A policy service that
accepts a connection and then never answers would hold the request with no limit, and the timeout bounds each attempt
(R1). Status 503 tells the client that the failure is temporary and on the server side, so the client can retry the
request later. The reason code separates this refusal from a refusal of the token itself (R3).

### Alternatives considered

- **A1. Let the request through without a policy decision when the policy service is unavailable.** Rejected by R3:
  a request that policy evaluation has not checked would reach the protected service.
- **A2. Refuse the request after the first failed attempt.** Rejected by R2: a short failure of the policy service
  would reach the client as a refusal.

## Consequences

Negative:

- An incoming request can wait for up to `<retry count>` + 1 attempts of 5 seconds each (R1, R2), plus the waits between
  them, before token-gate refuses it.
- While the policy service is overloaded, retries add up to `<retry count>` further calls for each incoming request
  (R2).

## Open points

- **O1.** How many retries does `internal/policyclient` make? The meeting notes say "a few times". The platform team
  decides. Affects R2.
- **O2.** The definition of **failed attempt** assumes that only a timeout, a connection error, and a 5xx status count
  as failures. Another answer is to count 429 as a failure as well, or every 4xx status. The platform team decides.
  Affects R2 and R3.
````

### Message to the user

I wrote ADR-0001 as `docs/adr/0001-retry-failed-policy-service-calls.md`. The repository has no records yet, so I used the default location and the full template. Its status is `Proposed`, and it can't be accepted while open points O1 and O2 remain. I have some questions for you:

1. **Owner:** Who owns this record? I left `<owner>` as a placeholder.
2. **Platform team account:** What GitHub account or team handle should the approver line show? I left `<platform team account>` as a placeholder.
3. **Retry count (O1):** The notes say "a few times", so R2 uses `<retry count>` instead of a number. What is the number?
4. **What counts as a failure (O2):** I assumed that a timeout, a connection error, and a 5xx status count as failures. Under that assumption, a 4xx status (including 429) and a deny decision are not retried. Is that right?
5. **Justification:** The meeting notes give no reasons for the decision. The reasons in **Justification** and the two rejected alternatives are my reading of the decision. Can someone who was in the meeting confirm them?
6. **Reading guide:** Should I add a guide in `docs/adr/README.md` and a paragraph in `AGENTS.md`? The guide maps layers to code paths, such as `policyclient` and `handler`. It also commits the team to a process: every change to code under those paths must end its commit message and pull request description with `Implements:` and `Defers:` trailers that name the rules it brings or leaves out. Without a guide, the record still has numbered rules, but no change owes the trailers.

The record has no **Confirmation** section because no tests for these rules exist yet. Add entries to it as the tests land.
