## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md):
  ADR-0005 R1 adds an exception to ADR-0004 R1. ADR-0006 replaces ADR-0004 R1 for the remaining releases.
- [ADR-0006: Let ordinary releases rest for 48 hours before publication](0006-let-ordinary-releases-rest-for-48-hours.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening and went out on Monday. The attack started on
Saturday.

Four teams have scripts that retry `POST /publish` when they receive HTTP 409.

## Decision

We will publish security hotfixes without a cooldown or a weekend delay.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix at once, without waiting for the cooldown or for a weekday.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For a security hotfix, `POST /publish` returns HTTP 202 where it would otherwise return HTTP 409
  because the tag cannot yet be published.

### Alternatives considered

- **A1. Apply a four-hour cooldown to security hotfixes.** The November attack began in less than four hours. R1
  excludes this delay.

## Consequences

Negative:

- Clients that retry on HTTP 409 receive HTTP 202 for the case in R3. The four teams' scripts may need changes to handle
  that response.

Follow-ups:

- Ask the release managers to add an exception for ADR-0005 R1 to
  example/org-release-standards ADR-0005 R3 in `example/org-release-standards`.
- When this record and ADR-0006 are accepted, add the corresponding links and rule relationships to ADR-0004.
````

### File: docs/adr/0006-let-ordinary-releases-rest-for-48-hours.md

````markdown
# Let ordinary releases rest for 48 hours before publication

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md):
  ADR-0006 R1 replaces ADR-0004 R1.
- [ADR-0005: Publish security hotfixes at once](0005-publish-security-hotfixes-at-once.md)

## Context

In March, two libraries were published within an hour of their tags and withdrawn the same day after their owners found
mistakes. Users had already upgraded.

## Decision

We will retain a cooldown for releases other than security hotfixes.

### Terms

- **Security hotfix**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a release
  that is not a security hotfix no earlier than that many hours after its tag was created.

## Consequences

Follow-ups:

- When this record and ADR-0005 are accepted, add the corresponding links and rule relationships to ADR-0004.
````

### Message to the user

ADR-0005 records the hotfix decision. ADR-0006 gives the remaining cooldown its own record. Both are proposed and need to be accepted together: until then, ADR-0004 R1 still governs the cooldown. ADR-0004 remains unchanged for now; add its links when the new records are accepted.

ADR-0005 R1 conflicts with example/org-release-standards ADR-0005 R3 until the release managers add an exception in their repository. The change to HTTP 202 also affects four teams’ retry scripts. No existing endpoint test is available to confirm that response; add one with the implementation.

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
- **R2** (`orders`). The service stores each idempotency key for 24 hours from the end of processing its order request.
````

### File: docs/adr/0010-source-the-order-book-from-an-event-journal.md

````markdown
---
status: Rejected
---

# Source the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. The screens read projections of the book.

In a trial, rebuilding a projection after a layout change took five hours. The exchange closes for 40 minutes each
night.

## Decision

We proposed writing order changes to an event journal and computing the current book from that journal. We declined
the proposal.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.

### Justification

The trial rebuild exceeded the exchange's nightly closure. A much faster rebuild would prompt another review of event
sourcing.

## Consequences

Negative:

- The proposal leaves the journal retention period undecided: two years and ten years were considered, with @data-lead
  responsible for the answer.
````

### Message to the user

ADR-0009 R2 now counts the 24 hours from the end of request processing. ADR-0010 records the declined event-sourcing proposal; its rejected rules do not bind changes.

The journal retention question remains unanswered. If event sourcing is reconsidered, should @data-lead choose two years, ten years, or another period?

Would you also like a reading guide for the records? It would map rules to code and require commits and pull request descriptions for governed changes to carry `Implements` and `Defers` trailers.
