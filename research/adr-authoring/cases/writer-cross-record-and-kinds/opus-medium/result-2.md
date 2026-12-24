## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let a tag rest for 48 hours before it is published, unless it is a security
  hotfix](0006-cooldown-except-security-hotfixes.md)
- [example/org-release-standards ADR-0005: Keep weekends free of
  releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and went out on Monday. The attack
started on Saturday and took less than 4 hours.

Clients ask the bot to publish a tag with `POST /publish`. While a tag may not be published yet, the bot answers
HTTP 409. Four teams have scripts that wait and ask again when they get that answer.

## Decision

We will publish a security hotfix as soon as a client asks for it, during the cooldown and on weekends too.

### Terms

- **hotfix release**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a hotfix release as soon as a client requests it with `POST /publish`, without
  waiting for the cooldown of ADR-0006 R1, and also on the days that
  example/org-release-standards ADR-0005 R3 covers.

#### Answer to the client

- **R2** (`api`). `POST /publish` answers HTTP 202, not HTTP 409, to a request for a hotfix release that arrives before
  the cooldown of ADR-0006 R1 has passed or on a day that example/org-release-standards ADR-0005 R3 covers.

#### Configuration

- **R3** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

### Alternatives considered

- **A1. Give hotfix releases a shorter cooldown of 4 hours.** Rejected by R1: the attack in November took less time than
  that.

## Consequences

Negative:

- A mistake in a hotfix release can reach users before anyone finds it, and on a weekend few people are on duty to
  respond (R1). In return, users get the fix without the delay of November.
- Scripts that wait and ask again on HTTP 409 get HTTP 202 for a hotfix release instead (R2).

Follow-ups:

- example/org-release-standards: replace example/org-release-standards ADR-0005 R3 with a rule that exempts the releases
  that example/release-bot ADR-0005 R1 covers.
- The four teams whose scripts wait on HTTP 409: check that the scripts handle HTTP 202.
````

### File: docs/adr/0006-cooldown-except-security-hotfixes.md

````markdown
# Let a tag rest for 48 hours before it is published, unless it is a security hotfix

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown, unless the tag belongs to a security hotfix.

### Terms

- **hotfix release**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except the tag of a hotfix release, which ADR-0005 R1 covers.
  The exception holds only while ADR-0005 R1 binds the change.

### Justification

ADR-0004 R1 has no exception, so it contradicts ADR-0005 R1. This record replaces it to add the exception and leaves the
length of the cooldown as it was. The cooldown keeps a record of its own because that is where people look it up.

## Consequences

Follow-ups:

- ADR-0004, once this record is accepted: set its status to `Superseded`, and add this record under its **Related ADRs**
  as "replaced whole by it".
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** holds the hotfix decision: immediate publication (ADR-0005 R1), the HTTP 202 answer (ADR-0005 R2), and `hotfix_bypass: true` (ADR-0005 R3). The 4-hour cooldown is recorded there as a rejected alternative.
- **ADR-0006** holds only the normal cooldown, still 48 hours. ADR-0004 is accepted and can't take an exception, so ADR-0006 replaces it whole and adds the exception for hotfixes.

**Before you merge or accept**

- Accept ADR-0005 and ADR-0006 together. Until ADR-0006 is accepted, ADR-0004 R1 still applies to hotfixes and contradicts ADR-0005 R1. I left ADR-0004 unchanged. On acceptance, it gets the status `Superseded` and a link to ADR-0006.
- The weekend ban needs a change by the release managers. example/org-release-standards ADR-0005 R3 is accepted, so they need a new record that replaces it with a rule that exempts the releases covered by example/release-bot ADR-0005 R1. Until then, the two rules conflict.
- The four teams should check what their scripts do with HTTP 202. No record decides the HTTP 409 answer that those scripts rely on. I didn't add a rule for it, but it may deserve a record of its own.

I haven't changed `.release-bot.yaml` or any code.

**Questions**

1. Has the team signed off on both records? If so, on what date? I would then set both to `Accepted` with that date and update ADR-0004.
2. Who may set the `security-hotfix` label? As written, anyone who can label a pull request can skip both the cooldown and the weekend ban. If you want to restrict that, it needs a rule in ADR-0005.
3. May I update `docs/adr/README.md` in the same change? It makes `Proposed` records bind, but doesn't say that an accepted rule governs until its replacement is accepted. A reader could therefore apply ADR-0005 and ADR-0006 too early. I would add:
   - when a `Proposed` rule doesn't bind: when it replaces, exempts a case from, clarifies, or conflicts with an accepted rule that has no exception pointing at it
   - that a rule named as replaced under **Related ADRs** no longer applies
   - **Related ADRs** in the list of sections to read before writing code
   - examples of the `Implements` and `Defers` trailers, and the conditions for using them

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
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of
  the processing of the request, not from its arrival.

### Justification

A request with a large batch of orders can take 3 hours to process. If the 24 hours started at its arrival, only 21 of
them would be left once it was processed (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps the current orders in PostgreSQL tables. With event sourcing, the tables that the screens read, the
projections, have to be rebuilt from the event journal whenever their layout changes. In a trial, one rebuild took
5 hours. The exchange is closed for 40 minutes a night.

## Decision

The design meeting on December 18, 2026 declined this proposal: we will write every change of an order to an event
journal, and compute the current order book from it.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.
- **R3** (`orders`). The service keeps each event in the event journal for `<journal retention>`.

### Justification

We declined the proposal because a rebuild of the projections does not fit into the time the exchange is closed at
night. We do not rule out event sourcing for good: with a much faster rebuild, we would look at it again.

## Open points

- **O1.** How long would the event journal have to be kept: 2 years or 10 years? @data-lead decides. Affects R3.
````

### Message to the user

I recorded both points from the December 18 meeting:

- **ADR-0009 R2** now says that the 24 hours count from the end of the processing of the request, not from its arrival. The record is still `Proposed`, so I edited the rule in place, and I added the 3-hour batch as the reason.
- **ADR-0010** is new and records event sourcing for the order book as `Rejected`. It gives the reason you declined it and says you would look at it again with a much faster rebuild. Its rules describe the proposal and bind nothing, so event sourcing isn't forbidden.

The journal retention question, 2 years or 10, stays in ADR-0010 as an open point for @data-lead. It doesn't need an answer before the record merges.

No earlier record uses a status for a declined proposal, so I chose `Rejected`. ADR-0010 has no `date` field because that field is for the date a decision was accepted.

**Questions**

1. What should happen when a repeated request arrives while the first one is still being processed? ADR-0009 R1 covers only a key that is already stored with its answer. With processing times of up to 3 hours, the repeat could enter the order twice. I suggest settling this before you approve ADR-0009.
2. How fast would a rebuild have to be for you to reconsider event sourcing? Your notes say only "much faster". If the bar is to fit into the 40 minutes the exchange is closed, I can add that to ADR-0010.
3. What problem was event sourcing meant to solve? Your notes don't say, and one sentence in ADR-0010 would help whoever raises it next.
