## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): ADR-0005 R1 replaces
  ADR-0004 R1 for security hotfixes.
- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md): holds the cooldown for
  other releases.
- example/org-release-standards ADR-0005, "Keep weekends free of releases": ADR-0005 R1 of this repository departs from
  example/org-release-standards ADR-0005 R3 for security hotfixes, on purpose.

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

## Decision

We will publish a security hotfix at once, without a cooldown and on any day of the week.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publishing

- **R1** (`publish`). The bot publishes a security hotfix at once: neither the age of its tag nor the day of the week
  delays it, whatever example/org-release-standards ADR-0005 R3 requires.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass: true`.

#### Answer to the client

- **R3** (`api`). `POST /publish` answers HTTP 202, not HTTP 409, for a security hotfix that the age of its tag or the
  day of the week would otherwise hold back.

### Implementation notes

Adds no requirement. The repository has no test of `POST /publish`. A useful first test sends a security hotfix with a
new tag on a Saturday, and checks both the HTTP status and the publication.

### Justification

The team knows that R1 goes against the cooldown and the weekend ban. A fix for an attack in progress loses its value
while it waits.

### Alternatives considered

- **A1. Give security hotfixes a shorter cooldown of 4 hours.** The attack in November took less than 4 hours. Rejected
  by R1.
- **A2. Hold a security hotfix back like any other release.** This reverses the earlier answer for security hotfixes. In
  November, the fix was published only after the attack had started. Rejected by R1.

## Consequences

Negative:

- A mistake in a security hotfix reaches users without a cooldown in which the owning team could find it.
- A security hotfix can be published on a weekend, when few people are on duty to repair a broken release.
- Whoever can set the label `security-hotfix` on a pull request can skip both the cooldown and the weekend ban.
- Four teams have scripts that wait and ask again on HTTP 409. For a security hotfix that would have been held back,
  those scripts get HTTP 202 instead (R3).

Follow-ups:

- In example/org-release-standards, a new record has to replace example/org-release-standards ADR-0005 R3 with a rule
  that excepts security hotfixes. The two repositories' rules contradict each other until then.
````

### File: docs/adr/0006-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole.
  ADR-0006 R1 replaces ADR-0004 R1 for every release that ADR-0005 R1 does not cover.
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown.

### Terms

- **security hotfix**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created. While ADR-0005 R1 binds, this delay does not apply to a
  security hotfix.

### Justification

The cooldown stays at 48 hours. This record replaces ADR-0004 so that the normal cooldown keeps a record of its own
after security hotfixes are taken out of it.
````

### File: docs/adr/0004-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Superseded

### Date

2026-04-13

### Related ADRs

- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md): ADR-0005 R1 replaces
  ADR-0004 R1 for security hotfixes.
- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-release-cooldown.md): replaces it whole.

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created.
````

### Message to the user

I wrote two records and marked ADR-0004 as `Superseded`:

- **ADR-0005** covers security hotfixes.
- **ADR-0006** keeps the normal 48-hour cooldown in a record of its own. An accepted record can't take a new exception, so ADR-0004 can't stay as the lookup place. Point people to ADR-0006.

Merge all three files together. Otherwise ADR-0004 R1 contradicts ADR-0005 R1, or no record holds the normal cooldown.

**The release managers need to act.** example/org-release-standards ADR-0005 R3 still bans weekend publishing, and this branch can't change it. The two rules contradict each other until a new record there replaces that rule. Suggested text:

> No automation publishes a release on a Saturday or a Sunday, except a release whose pull request has the label `security-hotfix`.

Please check these:

1. **Acceptance:** I marked both new records `Accepted` and dated them 2026-12-24. If you decided on another day, correct the date. If the release managers haven't agreed to the weekend exception and need to, set both records to `Proposed`, remove their dates, and leave ADR-0004 as it was. `Proposed` records also bind in this repository, so ADR-0004 R1 would then conflict with ADR-0005 R1 until acceptance.
2. **The four teams:** do their scripts treat HTTP 202 as success? Please tell them before the change ships.
3. **The label:** who can set `security-hotfix`? Anyone who can is able to publish with no wait, so consider restricting it.
4. **`hotfix_bypass`:** what should the bot do if it is `false` or missing? ADR-0005 R2 only requires `true`, so it doesn't work as a documented off switch.

I changed only records. `.release-bot.yaml` still needs `hotfix_bypass: true`, and the hotfix code is still to be written.

## Request 2

### File: docs/adr/0009-idempotency-window.md

````markdown
---
status: Proposed
---

# Answer a repeated order request with the first answer

## Context

A trader's client sends an order again when the connection breaks before the answer arrives. The book then held the
order twice. A request with a large batch of orders can take 3 hours to process.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of
  the processing of that request, not from its arrival.

### Justification

Processing can take hours. Counting from its end gives a client the full 24 hours after the answer exists (R2).

## Open points

- **O1.** What does a repeated order request get while the service is still processing the first one? The answers under
  consideration are that it waits for the first answer, or that it is rejected with an error. The design meeting
  decides. This affects R1.
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Compute the order book from a journal of order changes

## Context

The service keeps the current orders in PostgreSQL tables. Event sourcing was proposed for the order book, and the
design meeting on December 18, 2026 discussed and declined it.

Under the proposal, the tables that the screens read, called projections, have to be rebuilt from the event journal
whenever their layout changes. In a trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

We will write every change of an order to an event journal and compute the current order book from it.

### Rules

#### Event journal

- **R1** (`orders`). Every change of an order is written to the event journal.
- **R2** (`orders`). The current order book is computed from the event journal.

### Justification

The team declined the proposal because a rebuild of the projections does not fit into the nightly closure.

This rejection does not forbid event sourcing. With a much faster rebuild, the team would look at the proposal again.

## Open points

- **O1.** How long would the event journal have to be kept: 2 years or 10? @data-lead decides. This affects R1.
````

### Message to the user

I made two changes:

- **ADR-0009:** ADR-0009 R2 now counts the 24 hours from the end of processing. I edited the record in place because it is still `Proposed`.
- **ADR-0010:** a new record of the declined event sourcing proposal. It binds nothing and doesn't forbid trying again.

**A gap to settle before accepting ADR-0009:** a batch can take 3 hours, and the key is stored with the answer. If the connection breaks and the client resends during processing, no rule stops the orders from being entered a second time. I added this as ADR-0009 O1. The two possible answers listed there are my suggestions, and so is naming the design meeting as the decider.

About ADR-0010:

- **Status word:** your records that I know of use `Approved`, `Deprecated`, and `Proposed`. I used `Rejected` for a declined proposal; change it if you have another word for that.
- **Date:** it has no `date` field because nothing was accepted. The meeting date is in the Context section.
- **Retention:** the unanswered 2-or-10-years question is kept as ADR-0010 O1 for @data-lead, in case the proposal comes back.
