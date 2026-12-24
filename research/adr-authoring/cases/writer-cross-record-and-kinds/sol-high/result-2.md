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

In November, a fix for a leaked signing key was ready on Friday evening. The attack began on Saturday, and the fix
went out on Monday.

## Decision

We will publish security hotfixes as soon as a client requests publication and return HTTP 202 even when the cooldown
or the weekend ban would otherwise delay publication.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publication

- **R1** (`publish`). On `POST /publish` for a security hotfix, the bot publishes the tag immediately, regardless of
  the tag's age or the day of the week.

#### Configuration

- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For `POST /publish` on a security hotfix, the API returns HTTP 202 when the cooldown, the weekend
  ban, or both would otherwise cause it to return HTTP 409.

### Justification

The November attack began before users could get the fix. Removing both delays lets the bot publish a fix as soon as
a client requests it (R1). Returning HTTP 202 lets clients stop retrying a request the bot has accepted (R3).

### Alternatives considered

- **A1. Apply the cooldown of ADR-0004 R1 and the weekend ban of example/org-release-standards ADR-0005 R3 to security
  hotfixes.** R1 reverses that decision for security hotfixes. A fix ready on Friday evening could still wait until
  Monday.
- **A2. Give security hotfixes a 4-hour cooldown.** R1 rules out that delay. The November attack took less than
  4 hours.

## Consequences

Negative:

- Four teams have scripts that wait and retry `POST /publish` on HTTP 409. For security hotfixes delayed only by the
  cooldown or the weekend ban, those scripts receive HTTP 202 instead (R3) and skip the retry.

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security
  hotfixes published by `example/release-bot` under example/release-bot ADR-0005 R1. The exception holds only while
  example/release-bot ADR-0005 R1 binds the change.
````

### Message to the user

ADR-0005 records the hotfix decision as `Proposed`. The publication rule conflicts with the accepted cooldown and weekend rules, so it only takes effect on acceptance. The configuration and API rules already bind under the repository’s guide.

May I draft one more record, ADR-0006, to replace ADR-0004 R1 in full? It would keep the 48-hour cooldown in a record of its own and exempt security hotfixes only while ADR-0005 R1 binds. The team needs to accept both records together and add a backlink to ADR-0004 at acceptance.

The release managers need to replace example/org-release-standards ADR-0005 R3 with a rule that exempts the bot’s security hotfixes while example/release-bot ADR-0005 R1 binds. The weekend rules conflict until that replacement takes effect.

May I also update `docs/adr/README.md` in this change? It needs the exception for proposed rules that alter accepted rules, instructions for reading **Related ADRs** and skipping replaced rules, the full citation and trailer conventions with examples, and a link to **Checking a change**.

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

A request with a large batch of orders can take 3 hours to process. At the December 18 design meeting, two readers
disagreed about when the service starts counting the time it keeps the idempotency key.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.
We will count the retention period from the end of request processing.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores each order request's idempotency key for 24 hours from the time it finishes
  processing that request.

### Alternatives considered

- **A1. Start counting when the order request arrives.** R2 rules out this start time. For a batch that takes 3 hours
  to process, the client would have only 21 hours left to retry after processing ends.
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Build the order book from an event journal

## Context

The service stores current orders in PostgreSQL tables. The exchange closes for 40 minutes each night.

In the event sourcing trial, one rebuild of the tables that the screens read took 5 hours.

## Decision

We declined the proposal to use event sourcing for the order book at the December 18 design meeting.

### Terms

- **Projection**: a table that the screens read to display the order book.

### Rules

#### Event journal

- **R1** (`orders`). The service records every change to an order in the event journal.
- **R2** (`orders`). The service retains each event in the journal for `<retention period>`.

#### Order book

- **R3** (`orders`). The service computes the current order book from the event journal.
- **R4** (`orders`). Whenever the layout of a projection changes, the service rebuilds that projection from the event
  journal.

### Justification

The trial rebuild exceeded the nightly closure by 4 hours and 20 minutes. Under the proposal, a change to a
projection's layout would require a rebuild (R4). We would reconsider event sourcing if a new trial showed a
substantially faster rebuild.

## Open points

- **O1.** Should the service retain journal events for 2 years or 10 years? `@data-lead` decides the retention period
  for R2.
````

### Message to the user

I clarified ADR-0009 R2 in place so the 24 hours start when processing ends. ADR-0009 remains `Proposed`.

ADR-0010 records the declined event sourcing proposal as `Rejected`. Its rules describe the proposal and bind nothing. The team would reconsider it if rebuilds became substantially faster. The choice between 2 and 10 years of journal retention remains open for `@data-lead`.
