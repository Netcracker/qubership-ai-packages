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
  30 minutes. When it has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

## Open points

- **O1.** If an attempt is in progress at the 24-hour deadline, should the service mark the delivery as failed at the
  deadline or wait for that attempt's result? The team deciding the retry policy needs to settle this for R2.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry policy of ADR-0005 R2 determines when a delivery
that has not succeeded is marked as failed.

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

Some shops close and leave their endpoint registered. The service retries delivery of each new event for such a shop.
ADR-0005 R2 sets the retry policy.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Requiring three consecutive failures reduces the chance of
switching off an endpoint because of one failed event (R1).
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-versioned-file.md

````markdown
# Read webhook endpoints from a versioned file

## Status

Proposed

## Context

Endpoint configuration in environment variables has become hard to read with 40 shops. An `enabled` typo once kept an
endpoint running for a week.

## Decision

We will read webhook endpoints at startup from an operator-edited, versioned JSON file.

### Terms

- **Stops the start**: the service process exits before serving requests. A configuration parser meets this outcome by
  returning an error to the startup code.

### Rules

#### Configuration

- **R1** (`config`). At startup, the service reads endpoint configuration from `webhooks.json`.
- **R2** (`config`). The service validates `webhooks.json` against `internal/config/webhooks.schema.json` and stops the
  start if the file fails validation.
- **R3** (`config`). If `webhooks.json` contains a member unknown to the supported format, the service stops the start
  and reports the member's name.
- **R4** (`config`). When a new optional member is added to the webhook configuration format, its version stays the
  same.
- **R5** (`config`). When a member is removed from the webhook configuration format or changes meaning, its version
  increases.

### Justification

Rejecting unknown members makes a misspelled setting visible to the operator (R3).

## Consequences

Negative:

- A file that uses a new optional member stops an older service that does not recognize it (R3, R4).

## Open points

- **O1.** Where should the service look for `webhooks.json`: a fixed directory, its working directory, or a configured
  path? The team deciding configuration needs to settle the location for R1.
````

### File: internal/config/webhooks.schema.json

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

I updated ADR-0005 R2 and the proposed records that described the old retry window. The configuration record and schema are proposed as ADR-0008.

The endpoint ping is a separate decision from the file format. Should a separate ADR require `GET <url>/ping` before an endpoint is used? If so, what should the service do after a failed or malformed response, and when should it try again?

The open points also need decisions: where should the service find `webhooks.json`, and what should happen to an attempt still in progress at the 24-hour deadline?

The schema includes `events`, while ADR-0001 R1 requires delivery of each parcel event to every endpoint registered for it. Does `events` filter delivery, and, if so, should that rule be replaced?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp-and-sha256.md

````markdown
# Sign webhooks with a timestamp and SHA-256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to a
shop eight days later. The signature remained valid because it covered the body alone.

[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines HMAC.

## Decision

We will sign each webhook with HMAC-SHA256 over its timestamp and body.

### Rules

#### Signature

- **R1** (`signing`). The signature is the HMAC-SHA256 of the timestamp, a dot, and the request body, in lowercase
  hexadecimal.
- **R2** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the timestamp in seconds since 1970-01-01
  00:00:00 UTC.

### Alternatives considered

- **A1. Sign the timestamp and body with HMAC-SHA1.** The timestamp would let a verifier check freshness, but SHA-1
  would still fail the shop auditor's requirement (R1).
- **A2. Sign the body alone with HMAC-SHA1.** This is the earlier choice in ADR-0003 R2; it leaves the timestamp
  outside the signature and fails the auditor's requirement (R1).

## Consequences

Negative:

- Every shop must change its signature verification code to handle the new signed input and algorithm (R1, R2).

Follow-ups:

- @shop-support: tell shops about the signature change.
- Add the replacement backlink to ADR-0003 when this record is accepted.

## Open points

- **O1.** What exact text represents the timestamp in the header and signed input, and what encoding joins it to the
  request body? The team deciding the webhook contract needs to settle this for R1 and R2.
- **O2.** Is the timestamp set for each delivery attempt or once per event? The team deciding the webhook contract
  needs to settle this for R1 and R2.
- **O3.** What freshness window and clock-skew allowance should shops use, and should they reject duplicate deliveries
  within that window? The team deciding the webhook contract needs to settle the replay protection that accompanies
  R1 and R2.
````

### Message to the user

ADR-0008 proposes the signature change. ADR-0003 remains accepted and unchanged until the replacement is accepted; its per-shop key rule still applies.

A signed timestamp lets a shop check freshness, but it does not by itself reject a replay. The open points need decisions on timestamp representation, retry behavior, and verification.

The chart's key length is a separate decision. Should the platform team propose a record that replaces ADR-0004 R3? That record needs a chosen length and an upgrade plan that preserves each shop's key isolation and addresses existing keys.
