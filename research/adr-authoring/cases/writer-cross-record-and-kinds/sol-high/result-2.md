## Request 1

### File: docs/adr/0005-publish-security-hotfixes-immediately.md

````markdown
# Publish security hotfixes immediately

## Status

Proposed

## Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): ADR-0005 R1 adds an
  exception to ADR-0004 R1.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md):
  ADR-0005 R1 adds an exception to example/org-release-standards ADR-0005 R3.

## Context

In November, a fix for a leaked signing key was ready on Friday evening. The attack began on Saturday. The fix went
out on Monday.

### Goals

- **G1**. Get a security fix to library users as soon as the team requests publication.

## Decision

We will publish security hotfixes immediately, even during the cooldown or on a weekend.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publication

- **R1** (`publish`). When a client requests publication of a security hotfix, the bot publishes it immediately
  regardless of the age of the tag or the day of the week.

#### Configuration

- **R2** (`policy`). The repository's `.release-bot.yaml` sets `hotfix_bypass: true` for new installations and upgrades
  of existing installations.

#### HTTP response

- **R3** (`api`). For a request to publish a security hotfix, `POST /publish` returns HTTP 202.

### Justification

The delay in November left users exposed when the attack began. Either the cooldown of ADR-0004 R1 or the weekend
restriction of example/org-release-standards ADR-0005 R3 could delay another fix past the start of an attack.
Bypassing both serves G1 (R1).

### Alternatives considered

- **A1. Shorten the cooldown for security hotfixes to 4 hours.** The attack in November took less than 4 hours.
  Even that shorter wait could outlast an attack (G1). R1 rules out a cooldown for security hotfixes.

## Consequences

Negative:

- A team can publish a security hotfix before it finds a mistake that would lead it to withdraw the release.
  The team gives up that review time to get the fix to users sooner (R1).
- If a security hotfix breaks a library on a weekend, few people are on duty to repair it. The team accepts that
  risk to avoid delaying the fix until Monday (R1).
- Four teams have scripts that retry `POST /publish` after HTTP 409. For a security hotfix that would have received
  HTTP 409 during the cooldown, the scripts now receive HTTP 202 and skip that retry (R3).

Follow-ups:

- Ask the release managers to replace example/org-release-standards ADR-0005 R3 with a rule that exempts security
  hotfixes published under example/release-bot ADR-0005 R1.
````

### Message to the user

I drafted ADR-0005 as `Proposed`. Has the team signed off on it, and on what date?

I recommend a separate ADR-0006 for the 48-hour cooldown. It would replace ADR-0004 R1 in full, keep `cooldown_hours: 48`, and exempt security hotfixes only while ADR-0005 R1 binds. The two records need acceptance together. Until then, ADR-0004 R1 governs every tag. On acceptance, ADR-0004 would link to both records and retire. Should I draft ADR-0006?

The weekend exception conflicts with example/org-release-standards ADR-0005 R3 until the release managers replace that rule. A weekend publication that satisfies ADR-0005 R1 would violate the company rule.

I also recommend updating `docs/adr/README.md` in the same change. The guide needs to explain when proposed rules yield to accepted rules, how to read replacements under **Related ADRs**, and when to use the `Implements` and `Defers` trailers. Should I include that update?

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

The service can take 3 hours to process a request with a large batch of orders.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores each order request's idempotency key for 24 hours from the time it finishes
  processing the request.

### Justification

Starting the window when processing ends gives the client the full 24 hours to retry after the service finishes
the request, even for a large batch (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Decline event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. The event sourcing proposal called for a journal of every
change to an order. The service would compute the current order book from that journal.

The screens would read tables called projections. Each change to a projection's layout would require a rebuild
from the journal. In the trial, one rebuild took 5 hours. The exchange closes for 40 minutes each night.

## Decision

We declined the proposal to use event sourcing for the order book at the December 18 design meeting.

### Justification

The trial rebuild exceeded the nightly closure by 4 hours and 20 minutes. A layout change would therefore require
a rebuild that ran into trading hours at the speed we measured.

We would reconsider event sourcing if a new trial showed that a substantially faster rebuild could fit within the
nightly closure.

## Open points

- **O1.** Would the service need to retain the event journal for 2 years or 10 years? @data-lead would decide the
  retention period if we reopened the proposal.
````

### Message to the user

I clarified ADR-0009 R2 in place. The 24-hour window starts when the service finishes processing the request. ADR-0009 remains `Proposed`.

ADR-0010 records the rejection of event sourcing and leaves journal retention open for @data-lead. I used a rebuild that fits within the 40-minute nightly closure as a proposed test for reconsidering the decision. Did the team agree on that threshold, or should the record say only that a substantially faster rebuild would prompt another review?

Would you like a reading guide in `docs/adr/README.md`? Adding one would commit the team to mapping code paths to layers, checking changes against binding rules, and using `Implements` and `Defers` trailers in commit messages and PR descriptions for changes that implement or defer rules.
