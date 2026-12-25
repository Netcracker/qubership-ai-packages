## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. A shop's server was
down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. If it has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

## Open points

- **O1.** If an attempt is in progress at the 24-hour deadline, does its result still count, or is the delivery marked
  as failed at the deadline? The team decides; this affects R2.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry period is set by ADR-0005 R2.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until the retries of ADR-0005 R2 end.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoint registered. The service gives up on an event after the retry period of
ADR-0005 R2, and does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Requiring three failed events reduces the chance of
switching off an endpoint after one transient failure (R1).
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-file.md

````markdown
# Read webhook endpoints from a versioned file

## Status

Proposed

## Context

Operators keep endpoints in environment variables. With 40 shops, those variables are hard to read. A typo in
`enabled` once kept an endpoint running for a week.

## Decision

We will read webhook endpoints from a versioned JSON file that the operator edits.

### Terms

- **Stops the start**: the service exits before it serves requests. A parser meets this outcome by returning an error
  that causes the service to exit.

### Rules

#### Configuration

- **R1** (`config`). At startup, the service reads webhook endpoints from `webhooks.json`.
- **R2** (`config`). A webhook configuration file conforms to
  [the webhook configuration schema](../schema/webhooks.schema.json); a file that does not conform stops the start.
- **R3** (`config`). When a webhook configuration file contains an unknown member, the error that stops the start names
  that member.
- **R4** (`config`). Adding an optional member to the webhook configuration format leaves its version unchanged.
- **R5** (`config`). Removing a member from the webhook configuration format or changing a member's meaning requires a
  new version.

### Justification

Naming an unknown member helps an operator find a typo before the service uses the configuration (R3).

## Consequences

Negative:

- An older service stops at startup if its configuration contains an optional member added to the same format version
  after that service was released (R2, R3).
````

### File: docs/schema/webhooks.schema.json

````json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Webhook configuration",
  "type": "object",
  "additionalProperties": false,
  "required": ["version", "endpoints"],
  "properties": {
    "version": { "const": 1 },
    "endpoints": {
      "type": "array",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["shop", "url", "events"],
        "properties": {
          "shop": { "type": "string", "pattern": "^[a-z0-9-]{1,40}$" },
          "url": { "type": "string", "format": "uri", "pattern": "^https://" },
          "events": {
            "type": "array",
            "minItems": 1,
            "uniqueItems": true,
            "items": {
              "enum": ["parcel.created", "parcel.moved", "parcel.delivered", "parcel.returned"]
            }
          },
          "enabled": { "type": "boolean", "default": true },
          "note": { "type": "string", "maxLength": 200 }
        }
      }
    }
  }
}
````

### Message to the user

I updated ADR-0005 R2 and the dependent text in ADR-0006 R2 and ADR-0007. The retry deadline has one open point: should an attempt still in progress at 24 hours be allowed to succeed, or should the delivery be marked failed at the deadline?

I recorded the configuration file and its schema in ADR-0008. The proposed endpoint ping is a separate availability decision, so it needs its own record. It can also prevent delivery to a registered endpoint, which conflicts with accepted ADR-0001 R1; that record would need a replacement rule defining the exception. Should the ping decision proceed, and what should happen when the ping fails or returns a different response?

The schema is a new path outside the supplied layer map. Please update the reading guide to assign it to a layer. Does the guide already require the `Implements` and `Defers` trailers, or has the team opted out? Adding the trailers would commit code changes under the mapped paths to include them in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp.md

````markdown
# Sign webhooks with a timestamp and HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone sent a recorded `parcel.delivered` webhook to a shop
again eight days later. The signature remained valid because it covered the body alone.

The definition of HMAC is in [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104).

## Decision

We will sign each webhook with HMAC-SHA256 over its timestamp and body.

### Rules

#### Signature

- **R1** (`signing`). The signature is the HMAC-SHA256 of the timestamp header value, a dot, and the request body,
  in that order, in lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the timestamp in seconds since 1970.

### Alternatives considered

- **A1. Add the timestamp and keep HMAC-SHA1.** This would let a shop check the age of a webhook, but its auditor
  would still reject SHA-1. R1 selects HMAC-SHA256.

## Consequences

Negative:

- Every shop must change its signature verification code to handle the input and algorithm in R1 and the header in R2.
  The change lets shops include the timestamp in their verification.

Follow-ups:

- @shop-support: notify every shop about the signature change.
- Platform team: address the chart's generated key length for the new hash.
- On acceptance, add a backlink to this record under ADR-0003's Related ADRs, identifying the replacement of
  ADR-0003 R2 by ADR-0008 R1.

## Open points

- **O1.** What timestamp representation and byte encoding should the service use for R1 and R2? The team decides.
- **O2.** What freshness window should shops enforce, and how should they handle clock skew and repeated deliveries
  inside that window? The team and shops decide. R1 and R2 provide a signed timestamp but do not by themselves reject
  a replay.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2. ADR-0003 remains accepted and unchanged until the replacement is accepted; its per-shop key rule continues to apply. The open points block acceptance.

The chart's key length is a separate decision. ADR-0004 R3 allows a configured length as well as its default, so the platform team needs to choose the new requirement and address any conflict with that accepted rule in a separate record. ADR-0004 R2 also governs existing keys on upgrade.

Please update the reading guide if it lacks the required reading list, citation form, or trailer conditions. Does the guide already require the `Implements` and `Defers` trailers, or has the team opted out? Adding them would commit code changes under the mapped paths to include them in commit messages and pull request descriptions.
