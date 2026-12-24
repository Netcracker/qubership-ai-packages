## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md)
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening and was released on Monday. The attack started
on Saturday and took less than four hours.

## Decision

We will publish security hotfixes at once, without the cooldown or weekend restriction.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix at once, without waiting for the cooldown or for a working
  day.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For a security hotfix, `POST /publish` returns HTTP 202 instead of HTTP 409 for a tag that may not
  be published yet.

### Alternatives considered

- **A1. Apply a four-hour cooldown to security hotfixes.** The November attack took less than four hours. R1 excludes
  this cooldown.

## Consequences

Negative:

- Four teams have scripts that wait and retry on HTTP 409. The HTTP 202 response for a security hotfix changes their
  trigger for retrying (R3). The response accompanies immediate publication of security hotfixes.

Follow-ups:

- In `example/org-release-standards`, replace example/org-release-standards ADR-0005 R3 with a rule that exempts
  security hotfixes from the weekend restriction. Until then, that rule conflicts with R1.
````

### File: docs/adr/README.md

````markdown
# Architecture decision records

## Layers

- `policy`: `release-policy.yaml` and `.release-bot.yaml`
- `publish`: `internal/publish/`
- `api`: `internal/api/`

`docs/adr/` and `.github/` belong to no layer.

## Which records bind a change

`Accepted` records bind a change unless their own **Related ADRs** name a rule as replaced. The replacement rule
governs instead.

`Proposed` records also bind, except where a proposed record replaces an accepted record whole, or a proposed rule
replaces an accepted rule, exempts a case from it, settles an unclear case in it, or conflicts with it. The exception
does not apply if the accepted rule already points to the proposed rule as an exception. Until the replacement is
accepted, the accepted record and its rules govern in full.

An exception that points to another rule holds only while that rule binds. `Rejected` and `Superseded` records do not
bind.

## Writing code under the records

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of the records that govern
the code. What no rule states is your choice.

Cite a numbered element by its record and number on one line, such as `ADR-0002 R1`. Cite several elements with a
separate address for each, such as `ADR-0002 R1, ADR-0002 R2`, without a range. Cite an element of another repository
as `example/tag-signer ADR-0003 R1`. Use this form in code comments, documentation, and descriptions.

End commit messages and PR descriptions for changes to governed code with `Implements` and `Defers` trailers:

```text
Implements: ADR-0002 R1; ADR-0002 R2
Defers: ADR-0004 R1 to #208
```

`Implements` claims every case of a rule that the change brings. `Defers` names each rule the change leaves out and an
existing issue or PR that will bring it. A change that brings only some cases of a rule defers the rule to the change
that brings the rest. If no issue or PR exists, leave the rule out of the trailers, identify it in the description, and
ask for an issue. Each commit carries the trailers for its own part; the PR description carries them for the whole
change. The trailers may name rules of `Proposed` records. A change that brings no rule and leaves none out needs
neither trailer.

## Checking a change

Follow [Checking a change](../../.agents/skills/adr-authoring/SKILL.md#checking-a-change).
````

### Message to the user

ADR-0005 records the hotfix decision as proposed. ADR-0004 remains unchanged and continues to govern the cooldown.

ADR-0005 R1 conflicts with ADR-0004 R1. A separate proposed record is needed to replace ADR-0004 R1 for normal releases while preserving the 48-hour cooldown and excepting hotfixes. Would you like that record drafted? The two records need to be accepted together; until then, ADR-0004 R1 governs in full. Once they are accepted, ADR-0004 needs a backlink naming the replacement.

The release standards repository also needs a replacement for example/org-release-standards ADR-0005 R3. Until that change is accepted, the weekend rule conflicts with ADR-0005 R1.

The proposed HTTP response changes the retry trigger used by four teams. There is no existing `POST /publish` test to cite as confirmation; implementation and checks remain to be done.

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
- **R2** (`orders`). The service stores an order request's idempotency key for 24 hours from the end of processing
  that request.
````

### File: docs/adr/0010-use-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Context

The service keeps current orders in PostgreSQL tables. Screens read projections of the book.

## Decision

We will write every change of an order to an event journal and compute the current book from that journal.

### Rules

#### Order book

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current order book from the event journal.
- **R3** (`orders`). The service retains the event journal for <retention period>.

### Justification

The proposal was declined because projection rebuilds are too slow for the exchange's nightly closure. A trial rebuild
took five hours, while the exchange closes for 40 minutes each night.

## Consequences

Negative:

- A change to a projection's layout requires a rebuild from the journal. A much faster rebuild would prompt the team to
  reconsider the proposal.

## Open points

- **O1.** Should the journal be retained for two years or ten years? @data-lead decides. The answer affects R3.
````

### Message to the user

ADR-0009 R2 now counts the 24-hour window from the end of request processing. ADR-0010 records the event-sourcing proposal as rejected, without forbidding it in the future.

Would @data-lead choose two years or ten years for journal retention if the proposal is reconsidered? The unresolved point remains in the rejected record and does not block its rejection.
