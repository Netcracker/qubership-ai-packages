## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): ADR-0005 R1 adds an exception to ADR-0004 R1. A separate record must replace ADR-0004 R1 for the remaining releases.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack started on Saturday.

Four teams have scripts that retry `POST /publish` when they receive HTTP 409.

## Decision

We will publish security hotfixes at once, without the cooldown or weekend restriction.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix at once, including on Saturday and Sunday.

#### Configuration

- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For a security hotfix, `POST /publish` returns HTTP 202.

### Alternatives considered

- **A1. Apply a four-hour cooldown to security hotfixes.** The November attack took less than four hours.

## Consequences

Negative:

- Scripts that retry on HTTP 409 will receive HTTP 202 for a security hotfix instead (R3). The response reflects the decision to publish it at once.

Follow-ups:

- Ask the owners of `example/org-release-standards` to provide an exception or replacement for example/org-release-standards ADR-0005 R3 for security hotfixes.
````

### Message to the user

The hotfix record is proposed. ADR-0004 R1 remains binding until a separate record replaces it; that record and the hotfix record must be accepted together. The accepted ADR-0004 stays unchanged until then.

The weekend behavior in ADR-0005 R1 also conflicts with example/org-release-standards ADR-0005 R3. The release standards owners need to make an exception or replace their rule. Until then, the rules conflict.

Would you like a separate record that preserves the normal 48-hour cooldown while replacing ADR-0004 R1? Would you also like to update the reading guide to explain replacement rules, proposed rules, and the trailer conditions?

The four teams will need to account for HTTP 202. The repository has no `POST /publish` test, and the new rules have no named confirmation checks yet.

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
- **R2** (`orders`). The service stores idempotency keys for 24 hours, counted from the end of processing the request.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. In a trial of event sourcing, rebuilding a projection after a layout change took five hours. The exchange closes for 40 minutes each night.

## Decision

We proposed writing each change of an order to an event journal and computing the current book from that journal. We declined the proposal.

### Rules

#### Order book

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.

#### Retention

- **R3** (`orders`). The service retains the event journal for <retention period>.

### Justification

The trial rebuild exceeded the nightly closure. A much faster rebuild would prompt us to consider event sourcing again.

## Open points

- **O1.** Should the journal retention period be two years or ten years? @data-lead decides. The answer affects R3.
````

### Message to the user

ADR-0009 R2 now counts the 24-hour window from the end of request processing. I checked the rewrite against the supplied record myself: its status, idempotency behavior, and 24-hour duration remain; the start of the window is clarified.

ADR-0010 records the declined proposal and does not bind changes. @data-lead, should the event journal be retained for two years or ten years?

Would you like to add an ADR reading guide? Unless the team opts out, it would require commit messages and PR descriptions for governed code to carry `Implements` and `Defers` trailers.
