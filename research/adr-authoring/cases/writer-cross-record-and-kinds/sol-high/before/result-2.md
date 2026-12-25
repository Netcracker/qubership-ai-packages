## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately, including on weekends

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack started on Saturday, and the fix
went out on Monday.

### Goals

- **G1**. Minimize the time between a request to publish a security fix and its availability to users.

## Decision

We will publish security hotfixes as soon as a client requests publication, regardless of the age of the tag or the day
of the week.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). On a request to publish a security hotfix, the bot publishes the tag immediately, even during
  the cooldown of ADR-0004 R1 or on a weekend covered by example/org-release-standards ADR-0005 R3.

#### Configuration

- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass: true`, including on upgrade of an existing installation.
  The bot rejects the configuration if `hotfix_bypass` is missing or has any other value.

#### HTTP response

- **R3** (`api`). For a security hotfix, `POST /publish` returns HTTP 202 when the cooldown or the weekend restriction
  would otherwise cause it to return HTTP 409.

### Justification

The delay in November left users exposed when the attack began. Bypassing both restrictions lets the bot publish the
fix as soon as a client requests it (G1, R1). HTTP 202 lets the client proceed without retrying the request (R3).

### Alternatives considered

- **A1. Shorten the cooldown for security hotfixes to 4 hours.** The attack in November took less than 4 hours.
  Even that shorter cooldown could leave users exposed for the duration of an attack (G1, R1).

## Consequences

Negative:

- Four teams have scripts that wait and retry after HTTP 409. For a security hotfix that would have received HTTP 409,
  those scripts now receive HTTP 202 and skip the retry (R3).
- An existing installation that lacks `hotfix_bypass: true` needs a configuration change on upgrade to enable immediate
  publication (R2).

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security
  hotfixes from the weekend restriction while ADR-0005 R1 binds the change in `example/release-bot`.
- Ask the four teams to check how their scripts handle HTTP 202 for security hotfixes (R3).

## Open points

- **O1.** Should the release-bot team require existing installations to set `hotfix_bypass: true` on upgrade and reject
  missing or invalid values, as R2 assumes, or should the bot enable the bypass automatically on upgrade? How should it
  handle an explicit `false`?
````

### Message to the user

I propose a second record, ADR-0006, for the normal cooldown. It would replace ADR-0004 R1 in full, keep `cooldown_hours` at 48, and apply the wait only to releases other than security hotfixes. Shall I draft it?

**Accept ADR-0005 and ADR-0006 together.** ADR-0004 stays Accepted. Until the replacement takes effect, ADR-0004 R1 and ADR-0005 R1 contradict each other for hotfixes younger than 48 hours. On acceptance, add the replacement link to ADR-0004 and the link to the hotfix exception in ADR-0006.

The weekend conflict also needs a decision from the release managers. Until they replace example/org-release-standards ADR-0005 R3 with a rule that exempts security hotfixes while example/release-bot ADR-0005 R1 binds, the two rules contradict each other on weekends.

ADR-0005 is Proposed. O1 blocks acceptance. Should existing installations require an explicit `hotfix_bypass: true` on upgrade, or should the bot enable the bypass automatically? Should it reject an explicit `false` or disable the bypass?

There’s no `POST /publish` test to cite for ADR-0005 R3. I’d add a test that submits a hotfix during the cooldown on a Saturday and checks for HTTP 202.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Return the first response when a client repeats an order request

## Context

When a connection broke before a trader received a response, the client sent the order again and the book held it
twice. Processing a request with a large batch of orders can take 3 hours.

## Decision

We will store each order request's idempotency key with its response and return that response when a client repeats
the request while the key is stored.

### Rules

#### Repeated requests

- **R1** (`orders`). When an order request carries a stored idempotency key, the service returns the stored response
  and enters no order.
- **R2** (`orders`). The service stores an order request's idempotency key for 24 hours from the time it finishes
  processing that request.

### Justification

Starting the 24 hours at completion gives clients the full retry window after processing (R2). For a batch that takes
3 hours, starting at arrival would leave only 21 hours after completion.
````

### File: docs/adr/0010-decline-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. The exchange closes for 40 minutes each night.

In the trial, rebuilding one projection took 5 hours. A projection is a table that the trading screens read.
Under the proposal, each change to a projection's layout would require a rebuild from the event journal.

The December 18 design meeting left journal retention unresolved. `@data-lead` would decide whether to retain the
journal for 2 years or 10 years.

## Decision

We will write every change to an order to an event journal and compute the current order book from that journal.

### Rules

#### Order history

- **R1** (`orders`). The service records every change to an order in the event journal.

#### Current orders

- **R2** (`orders`). The service computes the current order book from the events in the journal.
- **R3** (`orders`). When a projection's layout changes, the service rebuilds that projection from the event journal.

### Justification

We declined event sourcing because the rebuild in the trial exceeded the nightly closure by 4 hours and 20 minutes
(R3). We would reconsider the proposal if a trial showed that a rebuild could finish within the 40-minute closure.
````

### Message to the user

I clarified ADR-0009 R2 in place and kept ADR-0009 Proposed. Who should check that the rewrite preserves the original decision? I checked it against the supplied text.

- The original duplicate-order incident remains in Context.
- The decision to store the key with the first response and reuse that response remains in the Decision.
- ADR-0009 R1 still returns the stored response and enters no order.
- ADR-0009 R2 retains 24 hours and now starts the clock when processing ends. The 3-hour batch illustrates the difference.

I recorded the declined proposal as Rejected in ADR-0010. It binds no change. I used the 40-minute nightly closure as a concrete threshold for reconsideration. The meeting notes called for a much faster rebuild. Is fitting the rebuild into that closure the criterion you want?

I left the 2-year or 10-year retention question with `@data-lead` in Context. I used `orders` for the proposed journal and projections because the repository has no layer guide.
