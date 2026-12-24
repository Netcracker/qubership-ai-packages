## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-let-a-tag-rest-before-publishing.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack started
on Saturday.

## Decision

We will publish a security hotfix at once, without a cooldown and also on weekends.

### Terms

- **hotfix release**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publishing

- **R1** (`publish`). The bot publishes a hotfix release at once. It does not wait for the cooldown of ADR-0006 R1, and
  it publishes on a Saturday or a Sunday too, despite example/org-release-standards ADR-0005 R3.
- **R2** (`api`). A `POST /publish` request for a hotfix release gets HTTP 202, not HTTP 409, where it arrives during the
  cooldown of ADR-0006 R1, or on a Saturday or a Sunday.

#### Configuration

- **R3** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

### Alternatives considered

- **A1. Hold a security hotfix like any other release.** A fix that is ready can then stay unpublished while an attack
  is under way, as happened in November.
- **A2. Give a hotfix release a shorter cooldown of 4 hours.** The attack in November took less than 4 hours.

## Consequences

Negative:

- A mistake in a hotfix release reaches users with no cooldown in which the owning team can find it (R1).
- A hotfix release can go out on a weekend, when few people are on duty to deal with a broken release (R1).
- Whoever can put the label `security-hotfix` on a release pull request can skip the cooldown and publish on a weekend
  (R1).
- Scripts of four teams wait and ask again on HTTP 409. For the hotfix requests that R2 covers, they get HTTP 202
  instead.

Follow-ups:

- Ask the release managers for an exception for hotfix releases to example/org-release-standards ADR-0005 R3, in
  example/org-release-standards.
- Tell the four teams with retry scripts about the HTTP 202 answer of R2.
````

### File: docs/adr/0006-let-a-tag-rest-before-publishing.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March, a library was published within an hour of its tag and withdrawn the same day, because the team that owns
it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown, except for a security hotfix.

### Terms

- **hotfix release**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except for a hotfix release, which follows ADR-0005 R1. This
  exception holds only while ADR-0005 R1 binds the change.

### Justification

ADR-0004 allows no exception for a hotfix release. This record takes over the normal cooldown, still 48 hours, and keeps
it in a record of its own.

## Consequences

Follow-ups:

- When this record is accepted, set ADR-0004 to `Superseded` and add "replaced whole by it" with a link to this record
  under its **Related ADRs**, in `docs/adr/0004-release-cooldown.md`.
````

### Message to the user

I wrote two records: ADR-0005 for security hotfixes, and ADR-0006, which keeps the normal 48-hour cooldown in a record of its own and replaces ADR-0004.

**Status.** Both are `Proposed` because I don't have the date of the sign-off. When was it decided, and by whom? The two records have to be accepted together. On acceptance, ADR-0004 becomes `Superseded` and links to ADR-0006. Until then, ADR-0004 R1 still applies to hotfixes, so don't merge hotfix code ahead of acceptance.

**Conflict with the organization standard.** ADR-0005 R1 contradicts example/org-release-standards ADR-0005 R3, and this branch can't change that record. The two conflict until the release managers add an exception, which for an accepted record means a new record there. Do they know about this decision?

**One risk to check.** The label `security-hotfix` alone skips both safeguards. If more people can set it than should be able to publish on a weekend, you may want a rule about who can.

**Not changed.** I didn't edit `.release-bot.yaml`, since I don't have its content. ADR-0005 R3 requires `hotfix_bypass: true` there. The repository also has no test of `POST /publish`, so neither record has a **Confirmation** section yet.

**Reading guide.** I suggest updating `docs/adr/README.md` in the same change. Shall I do it?

- It says `Proposed` records bind, but not that a `Proposed` rule which replaces or alters an accepted rule waits until it is accepted. That applies to both new records.
- Its reading list leaves out **Related ADRs**, and it doesn't say that a rule named there as replaced no longer applies.
- It names the `Implements` and `Defers` trailers without an example or their conditions.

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
````

### File: docs/adr/0010-compute-order-book-from-event-journal.md

````markdown
---
status: Rejected
---

# Compute the order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. Event sourcing for the order book was proposed, discussed, and
declined at the design meeting on December 18, 2026.

The screens read tables that the proposal would compute from the journal. Each such table has to be rebuilt from the
journal whenever its layout changes.

## Decision

We will write every change of an order to an event journal and compute the current order book from it.

### Terms

- **projection**: a table that the screens read and that is computed from the event journal.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.

### Justification

The proposal was declined because of the time it takes to rebuild the projections. In the trial, one rebuild took 5
hours, and the exchange is closed for only 40 minutes a night.

The proposal is not forbidden. A much faster rebuild would be a reason to look at it again.

## Open points

- **O1.** How long would the event journal have to be kept: 2 years or 10? @data-lead decides. It affects R1.
````

### Message to the user

I made both changes:

- **ADR-0009 R2** now counts the 24 hours from the end of processing. I edited the record in place, since it is still `Proposed`.
- **ADR-0010** records event sourcing as `Rejected`, so it forbids nothing. The retention question stays in it as ADR-0010 O1 for @data-lead, and it only needs an answer if the proposal comes back. `Rejected` may be a new status word in this repository, so rename it if you use another one for declined proposals.

**One gap in ADR-0009 to settle before you accept it:** what should a client get if it repeats a request while the first one is still being processed? With batches taking 3 hours, this can easily happen. No answer is stored yet, so ADR-0009 R1 doesn't clearly cover it, and the order could be entered twice. The options I see:

- reject the repeat with an "in progress" error;
- hold the repeat until the first answer is ready.

Either way, the service would have to store the key when the request arrives, and start the 24 hours when processing ends. Which do you want?
