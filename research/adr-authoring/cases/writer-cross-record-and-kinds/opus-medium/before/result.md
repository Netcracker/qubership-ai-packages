## Request 1

### File: docs/adr/0005-security-hotfixes.md

````markdown
# Publish a security hotfix at once, without a cooldown and on any day

## Status

Proposed

### Related ADRs

- [ADR-0006: Let a tag rest for 48 hours before it is published, except for a security hotfix](0006-cooldown-except-hotfixes.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and went out on Monday. The attack
started on Saturday.

The bot answers `POST /publish` with HTTP 409 while a tag may not be published yet.

## Decision

We will publish a release that is labeled as a security hotfix at once, and accept that it skips both the cooldown and
the weekend ban.

### Terms

- **hotfix release**: a release whose pull request has the label `security-hotfix`. A release that fixes a
  vulnerability but whose pull request lacks the label is not a hotfix release.

### Rules

#### Publishing

- **R1** (`publish`). The bot publishes a hotfix release at once, however recently its tag was created and on every day
  of the week, Saturday and Sunday included, unless R3 turns the bypass off. For a hotfix release, this rule wins over
  the cooldown of ADR-0006 R1 and over the weekend ban of
  example/org-release-standards ADR-0005 R3.

#### The answer to the client

- **R2** (`api`). `POST /publish` answers HTTP 202 for a hotfix release in every case where it would answer HTTP 409
  because of the cooldown or the weekend ban if the pull request lacked the label, unless R3 turns the bypass off.

#### The setting

- **R3** (`policy`, `publish`, `api`). `.release-bot.yaml` sets `hotfix_bypass: true`. Where the setting is missing or
  has another value, R1 and R2 do not apply, and the bot treats a hotfix release like a release whose pull request lacks
  the label.

### Alternatives considered

- **A1. Give a hotfix release a shorter cooldown of 4 hours.** Rejected by R1: the attack in November took less than 4
  hours.

## Consequences

Negative:

- A mistake in a hotfix release can reach users before the team that owns the library notices it, also on a weekend,
  when few people are on duty (R1). We accept this risk so that a fix is not held back while an attack is possible.
- Clients of `POST /publish` get HTTP 202 for a hotfix release in cases where they got HTTP 409 before (R2). Four teams
  have scripts that wait and ask again when they see HTTP 409.

Follow-ups:

- In example/org-release-standards, replace the accepted rule example/org-release-standards ADR-0005 R3 with one that
  has an exception for the releases that example/release-bot ADR-0005 R1 covers. The release managers own that
  repository.
- Tell the four teams whose scripts wait on HTTP 409 about the HTTP 202 answer, and have them check that their scripts
  handle it.

## Open points

- **O1.** What does the bot do where `hotfix_bypass` is missing or is not `true`? R3 assumes that the bot treats a
  hotfix release like any other release. The other answer is that the bot reports the setting as an error and does not
  start. The maintainers of example/release-bot decide. Affects R1, R2, and R3.
````

### File: docs/adr/0006-cooldown-except-hotfixes.md

````markdown
# Let a tag rest for 48 hours before it is published, except for a security hotfix

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): replaces it whole
- [ADR-0005: Publish a security hotfix at once, without a cooldown and on any day](0005-security-hotfixes.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown, except for the tag of a security hotfix.

### Terms

- **hotfix release**: as ADR-0005 defines it.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created, except for the tag of a hotfix release that ADR-0005 R1
  covers. The exception holds only while ADR-0005 R1 binds the change.

### Justification

ADR-0004 R1 has no exception, so it contradicts ADR-0005 R1 for a hotfix release. This record replaces ADR-0004 to add
the exception, and keeps the length of the cooldown (R1).

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded`, and add a line under its **Related ADRs**
  that says that this record replaces it whole.
````

### Message to the user

I wrote two records, both `Proposed`:

- **ADR-0005** holds the hotfix decision: immediate publication (ADR-0005 R1), the HTTP 202 answer (ADR-0005 R2), and `hotfix_bypass: true` (ADR-0005 R3). The 4-hour cooldown is recorded as a rejected alternative.
- **ADR-0006** holds the normal cooldown and nothing else. It stays at 48 hours, with an exception for hotfixes. ADR-0004 is accepted, so I can't add the exception there. ADR-0006 replaces it whole instead.

**Accept both records together.** Until ADR-0006 is accepted, ADR-0004 R1 stays in force and contradicts ADR-0005 R1. Your guide makes `Proposed` records bind, so this starts as soon as ADR-0005 merges. I left ADR-0004 unchanged. On acceptance, it gets the status `Superseded` and a link to ADR-0006, and both new records get their date.

**The weekend ban needs a change by the release managers.** example/org-release-standards ADR-0005 R3 is accepted and has no exception. They need to replace it with a rule such as: "No automation publishes a release on a Saturday or a Sunday, except a release that example/release-bot ADR-0005 R1 covers. The exception holds only while that rule binds the change." Until then, the two rules contradict each other.

**Still to do in this repository:** I changed no code or configuration. `.release-bot.yaml` still needs `hotfix_bypass: true`, and the hotfix code doesn't exist yet. There is also no test of `POST /publish`, so nothing shows the change from HTTP 409 to HTTP 202. I suggest adding that test with the code. The four teams should hear about the new answer before it ships.

Questions:

1. What should the bot do when `hotfix_bypass` is missing or not `true`? I assumed that it treats a hotfix like any other release. The alternative is that it reports an error and does not start. This is ADR-0005 O1, and it blocks acceptance.
2. Who may set the label `security-hotfix`? Your notes don't limit it, so anyone who can label a pull request could skip both the cooldown and the weekend ban. If you want a limit, I would add it as a rule to ADR-0005.
3. I took "November" to be November 2026 and the "March" of ADR-0004 to be March 2026. Is that right?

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
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of the
  processing of that request.

### Justification

A request with a large batch of orders can take 3 hours to process. If the 24 hours started when the request arrived,
such a request would leave the client only 21 hours to repeat it after the processing ends (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps the current orders in PostgreSQL tables. The proposal was to use event sourcing instead. We discussed
it at the design meeting on 2026-12-18 and declined it.

The exchange is closed for 40 minutes a night. In a trial of the proposal, one rebuild of the projections took 5 hours.

## Decision

The proposal was: "We will write every change of an order to an event journal and compute the current book from it." We
declined it, so the rules of this record bind no change.

### Terms

- **projection**: a table that the screens read and that is computed from the event journal.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to the event journal.
- **R2** (`orders`). The service computes the current book from the event journal.

### Justification

We declined the proposal because the projections have to be rebuilt from the journal whenever their layout changes, and a
rebuild takes far longer than the nightly closure.

We do not rule out event sourcing for good. We would look at it again with a much faster rebuild. A new proposal would
also have to settle how long the journal is kept. The answers under consideration were 2 years and 10 years, and
@data-lead was to decide, but the question was never answered.
````

### Message to the user

Both points from the meeting are in the records:

- **ADR-0009** is still `Proposed`, so I edited it in place. ADR-0009 R2 now counts the 24 hours from the end of the processing of the request. A short justification gives the reason, with the 3-hour batch as the example. ADR-0009 R1 is unchanged.
- **ADR-0010** is new and records event sourcing for the order book with the status `Rejected`. It binds nothing and forbids nothing. It gives the reason you declined and says that a much faster rebuild would reopen the question. ADR-0010 R1 and ADR-0010 R2 only describe what was proposed.

The retention question (2 years or 10) is in the justification of ADR-0010, not listed as an open point. @data-lead doesn't need to answer it unless the proposal comes back.

ADR-0010 has no `date` field, because that field holds the date a decision was accepted. The meeting date is in its context.

One question on ADR-0009: what should a client get when it repeats a request that is still being processed? With a batch that takes 3 hours, this can easily happen. ADR-0009 R1 returns the stored answer, but no answer exists yet at that point. The service could wait for the first answer, or reject the repeated request with an error that says that the first one is still running. I left this out of the record because the notes don't cover it, but I recommend settling it before you approve ADR-0009. Otherwise the order could still be entered twice.
