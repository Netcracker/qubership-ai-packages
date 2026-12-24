## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately and return HTTP 202

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md) — ADR-0005 R2 exempts security hotfixes from ADR-0004 R1. ADR-0005 R1 and ADR-0005 R3 add the configuration and API requirements.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md) — ADR-0005 R2 conflicts with example/org-release-standards ADR-0005 R3 for security hotfixes.

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack started on Saturday.
The fix went out on Monday.

### Goals

- **G1**. Get a security fix to users before attackers can exploit the flaw.

## Decision

We will enable immediate publication of security hotfixes, including on weekends.
We will return HTTP 202 for requests to publish them.

### Terms

- **Security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Configuration

- **R1** (`policy`). `.release-bot.yaml` sets `hotfix_bypass: true`.

#### Publication

- **R2** (`publish`). When a client requests publication of a security hotfix, the bot publishes the tag
  immediately, regardless of the tag's age or the day of the week.

#### API

- **R3** (`api`). For a request to publish a security hotfix, `POST /publish` returns HTTP 202.

### Justification

The delay in November gave attackers time to act before users could get the fix. Immediate publication
removes both sources of delay (R2, G1).

### Alternatives considered

- **A1. Keep the existing cooldown and weekend restrictions for security hotfixes.** The November
  release missed the start of the attack. R2 rejects both restrictions for security hotfixes.
- **A2. Use a 4-hour cooldown for security hotfixes.** The November attack took less than 4 hours.
  Even the shorter cooldown could leave users exposed for the entire attack (R2, G1).

## Consequences

Negative:

- Clients that receive HTTP 409 while a security hotfix is waiting for publication will receive HTTP 202
  (R3). Four teams have scripts that wait and retry on HTTP 409. Those scripts will skip that retry
  when the bot accepts the request for immediate publication.
- Teams have less time to catch mistakes before a security hotfix reaches users. On weekends, fewer
  people are on duty to handle a broken release. We accept those risks to get fixes to users sooner
  (R2, G1).

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that
  exempts security hotfixes from the weekend ban while ADR-0005 R2 in `example/release-bot` binds.
- When the cooldown replacement is accepted, add a backlink under **Related ADRs** in ADR-0004
  naming the replacement rule and the rule it replaces.
- Notify the four teams that maintain retry scripts of the response change in R3.
````

### Message to the user

I drafted ADR-0005 as `Proposed`. To keep the 48-hour cooldown in its own record, I propose a second record, ADR-0006, that replaces ADR-0004 R1 in full. It would retain the setting in `release-policy.yaml` and the wait from tag creation, with an exception for security hotfixes only while ADR-0005 R2 binds. ADR-0004 would stay `Accepted` and gain a backlink when the replacement is accepted.

**Should I draft ADR-0006 and submit it for acceptance together with ADR-0005?** Until then, ADR-0004 R1 governs every tag. The proposed immediate publication rule also conflicts with example/org-release-standards ADR-0005 R3 until the release managers replace that rule with one that exempts security hotfixes.

The four teams’ scripts will receive HTTP 202 in the hotfix cases where they now receive HTTP 409. I propose adding a `POST /publish` test that checks both the response and publication of a fresh tag on a weekend.

**Should I update `docs/adr/README.md` in the same change?** I’d add the precedence rules for proposed and replaced rules, include **Related ADRs** in the reading list, and document when to use or omit the two trailers, with examples and a link to the checking procedure.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Related ADRs

- [ADR-0003: Match orders by price and then by time](0003-match-by-price-and-time.md)
- [ADR-0006: Send each trade to the trader by mail](0006-send-trades-by-mail.md)

## Context

A trader's client sends an order again when the connection breaks before the answer arrives. The book then held the
order twice.

A request with a large batch of orders can take 3 hours to process. Two readers of R2 interpreted the start of the
retention period differently.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.
We will count the retention period from the end of processing.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores each order request's idempotency key for 24 hours from the time it finishes
  processing that request.

### Alternatives considered

- **A1. Start the retention period when the request arrives.** For a batch that takes 3 hours to process, the key
  would expire just 21 hours after processing ends. R2 gives clients the full period to retry after processing ends.
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Decline event sourcing for the order book

## Related ADRs

- [ADR-0003: Match orders by price and then by time](0003-match-by-price-and-time.md)
- [ADR-0006: Send each trade to the trader by mail](0006-send-trades-by-mail.md)

## Context

The service keeps current orders in PostgreSQL tables. The event sourcing proposal would record every change to
an order in an event journal and compute the current order book from that journal.

The screens read tables called projections. Under the proposal, each change to a projection's layout would require
a rebuild from the journal. In the trial, one rebuild took 5 hours. The exchange closes for 40 minutes each night.

## Decision

We declined the proposal to use event sourcing for the order book.

### Justification

The trial rebuild exceeded the nightly closure by 4 hours and 20 minutes. We would reconsider event sourcing
if a new trial showed a substantially faster rebuild.

## Open points

- **O1.** Should the service keep the event journal for 2 years or 10 years? @data-lead would decide the retention
  period if the proposal were revived. The question affects the proposed journal and no rules.
````

### Message to the user

I clarified ADR-0009 R2 in place. The 24 hours start when the service finishes processing the request. ADR-0009 remains `Proposed`.

ADR-0010 records the December 18 decision as `Rejected`. It leaves event sourcing open for reconsideration if rebuilds get substantially faster and preserves the unresolved retention question for @data-lead. I used `Rejected` for the declined proposal because the supplied records show no local status for that outcome.

I checked the revised ADR-0009 against the original. It preserves the stored-answer behavior, the protection against duplicate orders, and the 24-hour duration. Who should independently review the revision for any lost or added requirements?
