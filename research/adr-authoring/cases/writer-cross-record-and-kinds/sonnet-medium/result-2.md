## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-cooldown-before-publishing.md)
- example/org-release-standards ADR-0005: Keep weekends free of releases

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

Four teams have scripts that call `POST /publish`, and that wait and ask again when they get HTTP 409.

## Decision

We will publish a security hotfix at once, despite the cooldown and the weekend ban, and answer its publish request with
HTTP 202 where the bot would otherwise answer HTTP 409.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Security hotfixes

- **R1** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.
- **R2** (`publish`). The bot publishes a security hotfix as soon as it is requested, however recently its tag was
  created, and also on a Saturday or a Sunday.
- **R3** (`api`). For a security hotfix that is requested on a Saturday or a Sunday, or before the cooldown of
  ADR-0006 R1 has passed for its tag, `POST /publish` answers HTTP 202.

### Alternatives considered

- **A1. A cooldown of 4 hours for security hotfixes.** The attack in November took less than 4 hours. R2 rejects this
  option.

## Consequences

Negative:

- A mistake in a security hotfix reaches users without the time that the cooldown gives its owners to find it (R2).
- Anyone who can add the label `security-hotfix` to a release pull request can skip the cooldown and the weekend ban
  (R2).
- R2 goes against example/org-release-standards ADR-0005 R3, and we chose this deliberately. The two rules conflict
  until that rule has an exception for security hotfixes.
- The scripts of the four teams get HTTP 202 for a security hotfix where they got HTTP 409 (R3).

Follow-ups:

- Ask the release managers for a record in example/org-release-standards that replaces
  example/org-release-standards ADR-0005 R3 with a rule that exempts security hotfixes.
- Tell the four teams that their scripts can get HTTP 202 for a security hotfix.
````

### File: docs/adr/0006-cooldown-before-publishing.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Accepted

### Date

2026-12-24

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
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
  earlier than that many hours after the tag was created. The tag of a security hotfix is exempt as ADR-0005 R2 states,
  and this exemption holds only while ADR-0005 R2 binds the change.

### Justification

ADR-0004 is accepted, so it cannot take an exception for security hotfixes, and this record replaces it. The normal
cooldown stays at 48 hours and keeps a record of its own, where readers can look it up.
````

### File: docs/adr/0004-release-cooldown.md

````markdown
# Let a tag rest for 48 hours before it is published

## Status

Superseded

### Date

2026-04-13

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published](0006-cooldown-before-publishing.md): replaced whole by
  it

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

I wrote two records and retired one:

- **ADR-0005** covers security hotfixes.
- **ADR-0006** keeps the normal 48-hour cooldown in a record of its own and replaces ADR-0004, which I marked `Superseded`. An accepted record can't take the new exception in place.

Please check these before you merge:

1. **Status and date.** I marked both new records `Accepted`, dated today (2026-12-24). If you decided this on another day, change the date. If it still needs sign-off, set both to `Proposed`, remove the dates, and revert the ADR-0004 edit.
2. **Weekend ban.** ADR-0005 R2 conflicts with example/org-release-standards ADR-0005 R3 until the release managers replace that rule. Please raise it with them, because this branch can't change it.
3. **Who can add the label?** Anyone who can add `security-hotfix` can publish with no waiting period. Should only certain people be allowed to? That would be a new requirement, and I haven't added it.
4. **Code and configuration.** I changed only records. `.release-bot.yaml` still needs `hotfix_bypass: true`, and the repository has no hotfix code and no test of `POST /publish`.

I also suggest updating `docs/adr/README.md`; I haven't edited it:

- It makes every `Proposed` record bind, even one that replaces or contradicts an accepted rule. It should say that the accepted rule governs until the new record is accepted.
- It should say that a rule named as replaced under **Related ADRs** no longer applies.
- It names the `Implements` and `Defers` trailers but gives no example or conditions for them.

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
  the processing of that request.
````

### File: docs/adr/0010-event-sourced-order-book.md

````markdown
---
status: Rejected
---

# Compute the current order book from an event journal

## Context

The service keeps the current orders in PostgreSQL tables. At the design meeting on December 18, 2026, event sourcing for
the order book was proposed, discussed, and declined.

The screens read tables that would be projections of the journal. A projection has to be rebuilt from the journal
whenever its layout changes. In a trial, one rebuild took 5 hours. The exchange is closed for 40 minutes a night.

## Decision

We will write every change of an order to an event journal, and compute the current book from that journal.

### Rules

#### Event journal

- **R1** (`orders`). Every change of an order is written to the event journal.
- **R2** (`orders`). The current order book is computed from the event journal.
- **R3** (`orders`). The service keeps each event in the journal for `<retention period>`.

### Justification

We declined the proposal because a 5-hour rebuild does not fit into the 40 minutes for which the exchange is closed.

The decision does not forbid event sourcing. A much faster rebuild would be a reason to consider it again.

## Open points

- **O1.** How long must the journal be kept (R3): 2 years or 10? @data-lead decides.
````

### Message to the user

I made both changes:

- **ADR-0009 R2** now counts the 24 hours from the end of processing. I edited it in place because the record is still `Proposed`.
- **ADR-0010** records event sourcing as `Rejected`, so it binds nothing. The retention question stays open as ADR-0010 O1, which doesn't block a rejected record.

Two questions:

1. **What happens to a retry while the first request is still being processed?** ADR-0009 R1 covers only a stored key, and the record stores the key with its answer. If nothing is stored until processing ends, a client that reconnects during a 3-hour batch could enter the orders twice. Should the service record the key on arrival, and if so, what should a retry get before the answer exists?
2. **What problem was event sourcing meant to solve?** Your notes don't say, so ADR-0010 doesn't either. One or two sentences in its Context would help whoever reconsiders it.
