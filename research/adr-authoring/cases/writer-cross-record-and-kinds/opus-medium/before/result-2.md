## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish a security hotfix at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [ADR-0006: Let the tag of a normal release rest for 48 hours before it is published](0006-normal-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/HEAD/docs/adr/0005-quiet-weekends.md)

## Context

In November 2026, a fix for a leaked signing key was ready on a Friday evening and was published on Monday. The attack
started on Saturday.

Neither the cooldown of ADR-0004 R1 nor the weekend ban of example/org-release-standards ADR-0005 R3 has an exception
for a security fix.

## Decision

We will publish a security hotfix at once, without waiting for the cooldown to pass or for the weekend to end.

### Terms

- **security hotfix**: a release whose pull request has the label `security-hotfix`.

### Rules

#### Publishing

- **R1** (`publish`). Where `.release-bot.yaml` sets `hotfix_bypass` to `true`, the bot publishes a security hotfix as
  soon as a client requests it with `POST /publish`. For a security hotfix, this rule takes precedence over the cooldown
  of ADR-0006 R1 and over the weekend ban of example/org-release-standards ADR-0005 R3.
- **R2** (`policy`, `publish`). `.release-bot.yaml` sets `hotfix_bypass` to `true`. Where the setting is missing or has
  another value, the bot handles a security hotfix like a release without the label.

#### Answer to the client

- **R3** (`api`). `POST /publish` answers HTTP 202 to a request for a security hotfix that R1 publishes, also at a time
  when a release without the label may not be published yet.

### Alternatives considered

- **A1. Give security hotfixes a shorter cooldown of 4 hours.** Rejected by R1: the attack in November took less than
  4 hours.

## Consequences

Negative:

- A mistake in a security hotfix can reach users before the team that owns the library finds it, and on a weekend few
  people are on duty to repair it (R1). We accept this risk because an attack can start before the wait is over.
- Four teams have scripts that wait and ask again when `POST /publish` answers HTTP 409. For a security hotfix, these
  scripts get HTTP 202 in cases where they got HTTP 409 before (R3).
- An installation whose `.release-bot.yaml` lacks `hotfix_bypass` still holds up security hotfixes after an upgrade (R2).

Follow-ups:

- In example/org-release-standards, replace example/org-release-standards ADR-0005 R3 with a rule that excepts the
  releases that R1 publishes. The release managers own that repository.
- Tell the four teams about the HTTP 202 answer, and check that their scripts handle it.

## Open points

- **O1.** What does the bot do where `hotfix_bypass` is missing or is not `true`? R2 assumes that it handles a security
  hotfix like a release without the label. The other answer is that the bot fails at startup with an error that names the
  setting. The team that owns example/release-bot decides. Affects R1, R2, and R3.
````

### File: docs/adr/0006-normal-release-cooldown.md

````markdown
# Let the tag of a normal release rest for 48 hours before it is published

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md): this record replaces it
  whole
- [ADR-0005: Publish a security hotfix at once](0005-publish-security-hotfixes-at-once.md)

## Context

Twice in March 2026, a library was published within an hour of its tag and withdrawn the same day, because the team that
owns it found a mistake. Users had already upgraded.

## Decision

We will publish a tag only after a cooldown, unless ADR-0005 R1 publishes its release at once.

### Rules

#### Cooldown

- **R1** (`policy`, `publish`). `release-policy.yaml` sets `cooldown_hours` to 48, and the bot publishes a tag no
  earlier than that many hours after the tag was created. While ADR-0005 R1 binds a change, the tag of a release that
  ADR-0005 R1 publishes is excepted from this wait.

### Justification

The cooldown of ADR-0004 R1 applies to every tag, security hotfixes included. This record replaces ADR-0004 to add the
exception, and keeps the length of the cooldown. The cooldown has a record of its own so that readers find it by its
title.

## Consequences

Follow-ups:

- When this record is accepted, set the status of ADR-0004 to `Superseded`, and add a line under its **Related ADRs**
  that says that ADR-0006 replaces it whole.
````

### Message to the user

I wrote the hotfix decision as ADR-0005 and gave the normal cooldown a new record, ADR-0006. Both are `Proposed`.

**Why there are two records.** ADR-0004 is accepted, so its rule can't gain an exception. ADR-0006 replaces it whole: the cooldown stays at 48 hours, and the only change is the exception for hotfixes. ADR-0004 stays as it is for now. When ADR-0006 is accepted, ADR-0004 becomes `Superseded` and links to it, so people who look there still find the cooldown.

**Accept ADR-0005 and ADR-0006 together.** Until then, ADR-0004 R1 still applies to every tag and contradicts ADR-0005 R1. Your guide makes `Proposed` records bind, so that contradiction starts as soon as these records merge.

**The weekend ban needs a change by the release managers.** example/org-release-standards ADR-0005 R3 is in an accepted record that this branch can't change. It needs a new record there that replaces that rule with the same ban, except for releases that example/release-bot ADR-0005 R1 publishes. The two rules contradict each other until that happens. I listed this as a follow-up.

**Questions for you**

1. What should the bot do if `hotfix_bypass` is missing or not `true`? I assumed that it treats the hotfix like any other release (ADR-0005 R2). The alternative is that it fails at startup with an error that names the setting. This is ADR-0005 O1, and it blocks acceptance.
2. Who may set the `security-hotfix` label? As written, anyone who can label a pull request can skip the cooldown and the weekend ban. If you want to limit that, it needs another rule.
3. Do the scripts of the four teams handle HTTP 202? They will now get it for hotfixes where they used to get HTTP 409.

**Not done here**

- I didn't change `.release-bot.yaml`. It still needs `hotfix_bypass: true`, and the hotfix code still has to be written.
- Neither record has a **Confirmation** section, because the repository has no test of `POST /publish`. A test that requests a hotfix during the cooldown and on a weekend, and expects HTTP 202, would be a good first one.
- I wrote no rule for the HTTP 409 that other releases get. No record decides that answer, and your notes don't change it.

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

A request with a large batch of orders can take 3 hours to process.

## Decision

We will store the idempotency key of each order request with its answer, and answer a repeated request from there.

### Rules

#### Repeated requests

- **R1** (`orders`). An order request whose idempotency key is stored gets the stored answer, and enters no order.
- **R2** (`orders`). The service stores the idempotency key of an order request for 24 hours, counted from the end of
  the processing of that request.

### Justification

If the 24 hours started when the request arrives, a request that takes 3 hours to process would leave the client only
21 hours to repeat it after the processing ends (R2).
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps the current orders in PostgreSQL tables. With event sourcing, it would keep a journal of events
instead, and the screens would read projections: tables that are computed from the journal.

Projections have to be rebuilt from the journal whenever their layout changes. In a trial, one rebuild took 5 hours. As
of December 2026, the exchange is closed for 40 minutes a night.

The proposal left open how long the journal would have to be kept: 2 years or 10 years. That question is for @data-lead
to decide, and it needs an answer if the proposal is made again.

## Decision

The proposal was to write every change of an order to an event journal and to compute the current book from it. We
declined it at the design meeting on December 18, 2026.

### Justification

A rebuild that takes 5 hours does not fit into the 40 minutes for which the exchange is closed, so we could not change
the layout of a projection overnight.

This record does not forbid event sourcing. We would look at the proposal again if a rebuild became much faster.
````

### Message to the user

Both points from the December 18 meeting are now in the records.

**ADR-0009 (edited).** ADR-0009 R2 now says that the 24 hours count from the end of the processing of the request. I added the 3-hour batch as the reason. The record was still `Proposed`, so I edited it in place, and it stays `Proposed`.

**ADR-0010 (new).** It records that event sourcing was proposed and declined, with the rebuild time as the reason. It has no rules, so it forbids nothing, and it says that you would look again with a much faster rebuild. The question of 2 or 10 years is there too, as one for @data-lead if the proposal comes back. Nobody has to answer it now.

I used the status `Rejected`, which none of the three records I saw uses. `Deprecated` marks a decision that was once in force, as in ADR-0006, and this one never was. I left out the `date` field because it holds the date a decision was accepted. The meeting date is in the text instead.

**Questions for you**

1. What should a repeated request get while the first one is still being processed? ADR-0009 R1 returns the stored answer, but no answer exists yet at that point. With a 3-hour batch, a client whose connection breaks could easily hit this case, and the orders could be entered twice. The service could, for example, wait for the first answer or reject the repeat with an error. I left the record as it is on this point, and I suggest settling it before you accept ADR-0009.
2. What was event sourcing meant to improve? Your notes don't say. Adding it to ADR-0010 would help whoever weighs the idea next spring.
