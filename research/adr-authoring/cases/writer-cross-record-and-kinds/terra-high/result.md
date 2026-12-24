## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): ADR-0005 R1 exempts security hotfixes from ADR-0004 R1.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening and released on Monday. The attack started on Saturday.

Four teams have scripts that wait and retry when `POST /publish` returns HTTP 409.

## Decision

We will publish security hotfixes at once, including on weekends, and return HTTP 202 to their clients.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix without waiting for the cooldown or for a weekday.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). When `POST /publish` requests publication of a security hotfix, the bot returns HTTP 202 instead of HTTP 409 for the cooldown or weekend restriction.

### Alternatives considered

- **A1. Use a four-hour cooldown for security hotfixes.** The November attack began in less than four hours. R1 rejects this delay.
- **A2. Apply the normal cooldown and weekend restriction to security hotfixes.** These restrictions delayed the November fix until after the attack began. R1 reverses that treatment.

## Consequences

Negative:

- Clients that retry on HTTP 409 receive HTTP 202 for a security hotfix under R3. Their scripts may need changes to handle that response.

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security hotfixes. Until then, that rule conflicts with R1.
- When this record and the replacement for ADR-0004 R1 are accepted, add the corresponding relation to ADR-0004.
````

### Message to the user

ADR-0005 records the hotfix decision as Proposed. ADR-0004 remains unchanged and continues to govern the cooldown until its replacement is accepted.

The normal cooldown needs a separate proposed record to replace ADR-0004 R1 in full, preserving the 48-hour cooldown for other releases and pointing to ADR-0005 R1 for the exception. Both records need to be accepted together. Shall I draft that record?

The release managers need to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security hotfixes. The rules conflict until they do.

The reading guide also needs an update: it should include the accepted-rule exception for Proposed records, add Related ADRs to the reading list, and spell out the trailer conditions and examples. Shall I update it in the same change?

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Context

A trader's client sends an order again when the connection breaks before the answer arrives. The book then held the
order twice.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores each idempotency key for 24 hours from the end of processing its request.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Related ADRs

- [ADR-0003: Match orders by price and then by time](0003-match-by-price-and-time.md)
- [ADR-0006: Send each trade to the trader by mail](0006-send-trades-by-mail.md)
- [ADR-0009: Answer a repeated order request with the first answer](0009-idempotency-window.md)

## Context

The service keeps current orders in PostgreSQL tables. In a trial of event sourcing, rebuilding a projection after a layout change took five hours. The exchange closes for 40 minutes each night.

## Decision

We proposed writing every order change to an event journal and computing the current book from that journal. We declined the proposal.

### Rules

#### Order book

- **R1** (`orders`). The service writes every change of an order to an event journal and computes the current book from that journal.
- **R2** (`orders`). The service retains the event journal for `<retention period>`.

### Justification

Projection rebuilds after layout changes exceeded the exchange's nightly closure in the trial. A much faster rebuild would prompt the team to reconsider event sourcing.

## Open points

- **O1.** Should the journal retention period in R2 be two years or ten years? @data-lead decides.
````

### Message to the user

ADR-0009 R2 now counts the 24-hour window from the end of request processing. The rejected ADR-0010 records the event-sourcing proposal, the rebuild result, and the unresolved retention period; its rules do not bind changes.

Would the team like a reading guide for the ADRs? The standard guide asks code changes to end their commit messages and PR descriptions with `Implements` and `Defers` trailers; the team can also adopt a guide without those trailers.
