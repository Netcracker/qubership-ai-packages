## Request 1

### File: docs/adr/0005-publish-security-hotfixes-at-once.md

````markdown
# Publish security hotfixes at once

## Status

Proposed

### Related ADRs

- [ADR-0004: Let a tag rest for 48 hours before it is published](0004-release-cooldown.md):
  ADR-0005 R1 replaces ADR-0004 R1 for security hotfixes. A separate replacement rule is needed for other releases.
- [example/org-release-standards ADR-0005: Keep weekends free of releases](https://github.com/example/org-release-standards/blob/main/docs/adr/0005-quiet-weekends.md)

## Context

In November, a fix for a leaked signing key was ready on Friday evening but was released on Monday. The attack began on
Saturday.

Four teams have scripts that retry `POST /publish` when they receive HTTP 409.

## Decision

We will publish security hotfixes at once and accept their publish requests with HTTP 202.

### Terms

- **Security hotfix**: a release whose pull request has the `security-hotfix` label.

### Rules

#### Publication

- **R1** (`publish`). The bot publishes a security hotfix at once, without waiting for a cooldown or a working day.
- **R2** (`policy`). `.release-bot.yaml` sets `hotfix_bypass` to `true`.

#### API

- **R3** (`api`). For a security hotfix, `POST /publish` returns HTTP 202.

### Alternatives considered

- **A1. Apply a 4-hour cooldown to security hotfixes.** The November attack began in less than 4 hours. R1 excludes
  this delay.

## Consequences

Negative:

- Clients that retry on HTTP 409 receive HTTP 202 for a security hotfix instead (R3). The four teams' scripts may need
  changes to handle that response.

Follow-ups:

- Replace ADR-0004 R1 with a rule for releases other than security hotfixes, and accept that replacement together with
  this record.
- Ask the release managers to add an exception for security hotfixes to example/org-release-standards ADR-0005 R3.
  Until then, that rule and R1 conflict for security hotfixes on weekends.
- Coordinate the HTTP response change with the four teams that maintain retry scripts.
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

`Accepted` records bind a change, except for rules their own record names as replaced under **Related ADRs**.
`Rejected` and `Superseded` records do not bind.

`Proposed` records also bind, except where a proposed record replaces an accepted record whole, or a proposed rule
replaces an accepted rule, exempts a case from it, settles an unclear case in it, or conflicts with it. In those cases,
the proposed rule does not bind unless the accepted rule already has an exception pointing to it. Until the replacement
is accepted, the accepted record and its rules govern in full.

An exception pointing to another rule holds only while that rule binds.

## Writing code under the records

Read **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and **Implementation notes** of the records that
govern the code. A rule whose own record names it as replaced under **Related ADRs** does not apply; the replacing rule
governs instead. What no rule states is your choice.

Cite a numbered element by its record and number on one line, such as `ADR-0002 R1`. Cite several elements with a
complete address for each, such as `ADR-0002 R1, ADR-0002 R2`. Cite an element of another repository as
`example/tag-signer ADR-0003 R1`.

End commit messages and PR descriptions for changes to governed code with `Implements` and `Defers` trailers when they
apply. For example:

```text
Implements: ADR-0002 R1; ADR-0002 R2
Defers: ADR-0004 R1 to #208
```

`Implements` claims every case of a rule. If a change brings only some cases, name the rule under `Defers` with the
existing issue or PR that will bring the rest. A `Defers` target must exist. If no target exists, ask for an issue,
leave the rule out of the trailers, and say in the description which rule has no issue yet. A change that brings no
rule and leaves none out needs neither trailer.

Each commit in a PR carries the trailers for its own part. The PR description carries them for the whole change.
Trailers may name rules of a `Proposed` record.

## Checking a change

Follow "Checking a change" in `.agents/skills/adr-authoring/SKILL.md`.
````

### Message to the user

ADR-0005 records the hotfix decision as proposed. ADR-0004 remains accepted and unchanged; its cooldown rule governs until a replacement is accepted.

Would you like a separate ADR for the normal 48-hour cooldown? It must replace ADR-0004 R1 in full and be accepted together with ADR-0005. The release managers also need to add a hotfix exception to example/org-release-standards ADR-0005 R3; until then, the weekend rules conflict.

The hotfix code, configuration change, and API test still need implementation. The four teams that retry on HTTP 409 should be consulted about the HTTP 202 response.

The reading guide has been updated to describe proposed-rule precedence, replacement rules, and trailer conditions.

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
- **R2** (`orders`). The service stores idempotency keys for 24 hours after processing of the request ends.
````

### File: docs/adr/0010-event-sourcing-for-the-order-book.md

````markdown
---
status: Rejected
---

# Use event sourcing for the order book

## Related ADRs

- [ADR-0003: Match orders by price and then by time](0003-match-by-price-and-time.md)
- [ADR-0006: Send each trade to the trader by mail](0006-send-trades-by-mail.md)

## Context

The service keeps current orders in PostgreSQL tables. Screens read projections of the book.

In a trial, rebuilding a projection from an event journal took 5 hours. The exchange closes for 40 minutes each night.

## Decision

We declined to use an event journal as the source for the current order book.

### Rules

#### Event journal

- **R1** (`orders`). The service writes every change of an order to an event journal.
- **R2** (`orders`). The service computes the current book from the event journal.

### Justification

A change to the layout of a projection requires a rebuild. The trial rebuild exceeded the nightly closure by more than
4 hours.

## Consequences

Follow-ups:

- Revisit event sourcing if projection rebuilds become much faster.

## Open points

- **O1.** Would the event journal be retained for 2 years or 10 years? @data-lead would decide the retention period.
  This question affects any future rule on journal retention.
````

### Message to the user

ADR-0009 R2 now counts the 24-hour retention period from the end of request processing. ADR-0010 records the event-sourcing proposal as rejected, with faster rebuilds as the condition for reconsidering it. The journal retention period remains open for @data-lead.
