## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and was released on Monday. The attack started
on Saturday and took less than four hours.

## Decision

We will publish security hotfixes at once and accept their publication requests with HTTP 202.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix at once, without waiting for the cooldown of ADR-0004 R1 or
  the weekend restriction of example/org-release-standards ADR-0005 R3.

#### Configuration

- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For a security hotfix, `POST /publish` returns HTTP 202.

### Alternatives considered

- **A1. Apply a four-hour cooldown to security hotfixes.** The November attack took less than four hours (R1).

## Consequences

Negative:

- Clients that receive HTTP 202 for a security hotfix instead of HTTP 409 may need changes. Four teams have scripts that
  wait and retry on HTTP 409 (R3).

Follow-ups:

- Ask the owners of example/org-release-standards to change example/org-release-standards ADR-0005 R3 to permit
  security hotfixes on weekends.
````

### Message to the user

ADR-0005 records the hotfix decision as Proposed. Its publication rule conflicts with the accepted cooldown rule and the organization’s weekend restriction.

The normal cooldown needs a separate replacement record so it remains a decision of its own. Would you add that record to replace ADR-0004 R1, retaining the 48-hour cooldown with an exception for ADR-0005 R1 while that rule binds? The two new records need to be accepted together. ADR-0004 stays unchanged until acceptance, when it needs a backlink naming the replacement.

The release standards owners also need to amend or replace example/org-release-standards ADR-0005 R3. Until they do, its weekend rule conflicts with ADR-0005 R1.

The reading guide should also be updated to explain replacement precedence, the exception for Proposed rules that conflict with Accepted rules, and the trailer conditions. Would you include that update?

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
- **R2** (`orders`). The service stores idempotency keys for 24 hours from the end of processing the request.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. Screens read projections of the book.

In a trial, rebuilding a projection took five hours. The exchange closes for 40 minutes each night.

## Decision

We proposed writing each change of an order to an event journal and computing the current book from that journal. We
declined the proposal.

### Rules

#### Order book

- **R1** (`book`). The service writes every change of an order to an event journal and computes the current book from
  that journal.
- **R2** (`book`). The service keeps the event journal for <retention period>.

### Justification

Projection layouts can change, requiring a rebuild from the journal. The trial rebuild exceeded the nightly closure by
more than four hours.

## Consequences

Follow-ups:

- Revisit event sourcing if projection rebuilds become much faster.

## Open points

- **O1.** Should the journal retention period in R2 be two years or ten years? @data-lead decides.
````

### Message to the user

ADR-0009 R2 now counts the 24-hour window from the end of request processing. ADR-0010 records the event-sourcing proposal as Rejected, with the retention question left open for @data-lead.

Would you add a reading guide for the records? It would map code paths to layers and require commit messages and PR descriptions for governed code changes to carry `Implements` and `Defers` trailers.
