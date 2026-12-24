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
  30 minutes. If it has not succeeded 24 hours after the first attempt, the service marks it as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry schedule of ADR-0005 R2 determines when a delivery
is marked as failed.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until the retries of ADR-0005 R2 end, at
  most 24 hours after the first attempt.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

## Context

Some shops close and leave their endpoint registered. The service gives up on an event after the retry period and does
so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Three consecutive failed events indicate a persistent
problem (R1).
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-file.md

````markdown
# Read webhook endpoints from a versioned file

## Status

Proposed

## Context

Endpoint configuration in environment variables has become hard to read with 40 shops. A typo in `enabled` once kept an
endpoint running for a week.

## Decision

We will read webhook endpoints from a versioned JSON file that an operator edits.

### Terms

- **stops the start**: the service process exits before serving requests. A configuration parser meets this outcome by
  returning an error to the process.

### Rules

#### Configuration

- **R1** (`config`). At startup, the service reads webhook endpoint configuration from `webhooks.json`.
- **R2** (`config`). The webhook configuration file conforms to `internal/config/webhooks.schema.json`. If it does not
  conform, the service stops the start.
- **R3** (`config`). The service reads version 1 of the webhook configuration format. A file with any other version
  stops the start.
- **R4** (`config`). An unknown member in a webhook configuration file stops the start, and the error identifies the
  member.
- **R5** (`config`). Adding an optional member to the webhook configuration format does not raise its version.
- **R6** (`config`). Removing a member from the webhook configuration format or changing a member's meaning raises its
  version.

### Justification

Rejecting unknown members makes a misspelled setting visible before the service uses the configuration (R4).

## Open points

- **O1.** Should the service accept a new optional member in a version 1 file when an older service does not recognize
  it, or should the older service stop the start under R4? The decision belongs to the format owners and affects R4 and
  R5.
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

I updated ADR-0005 R2 and the dependent wording in ADR-0006 R2 and ADR-0007. The file format is in ADR-0008 and its schema.

The endpoint ping is a separate decision, so I left it out of ADR-0008. Would you like a separate ADR for the `GET <url>/ping` gate? It would also need to resolve its relationship with the delivery guarantee in ADR-0001 R1, which remains accepted.

For ADR-0008 O1, should an older service reject a file that uses a new optional member, even though that member does not raise the format version? Should `enabled` default to `true` when absent, and should `events` filter which events an endpoint receives? If so, the delivery rule in ADR-0001 R1 may need a replacement.

For ADR-0005 R2, what happens to an attempt still in flight at the 24-hour boundary? For the ping decision, how should the service construct the ping URL when the configured URL has a path, query, or trailing slash, and what should it do after a failed ping?

I checked the rewritten records against the supplied text myself. Would you like a second reader to check that no decision or fact was lost?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp.md

````markdown
# Sign webhooks with a timestamp and HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.
  ADR-0008 R2 adds a timestamp header.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to a shop
eight days later. The signature remained valid because it covered the body alone.

## Decision

We will sign each webhook with HMAC-SHA256 over its timestamp and body.

### Rules

#### Signature

- **R1** (`signing`). The signature is the HMAC-SHA256 of the timestamp, a dot, and the request body, in lowercase
  hexadecimal.
- **R2** (`signing`). Each webhook carries its timestamp in the `X-Parcel-Timestamp` header as seconds since
  1970-01-01T00:00:00Z.

### Implementation notes

Adds no requirement. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) describes HMAC.

### Alternatives considered

- **A1. Add the timestamp and keep HMAC-SHA1.** This would address the replay problem only if shops also checked the
  timestamp's age, and it would not satisfy the auditor (R1).

## Consequences

Negative:

- Every shop must change its signature verification code to accept the new signature (R1, R2).

Follow-ups:

- @shop-support: tell shops about the signature change.
- Platform team: decide how the chart's generated key length will change for HMAC-SHA256, including existing keys.
- When this record is accepted, add a related ADR entry to ADR-0003 naming the replacement and addition.

## Open points

- **O1.** What timestamp age and clock-skew limits should shops use to reject replays, and who decides those limits?
  The answer affects how R2 addresses the replay described in Context.
- **O2.** How is the timestamp encoded for the HMAC input, and is it exactly the value sent in the header? The
  signature owners must decide; the answer affects R1 and R2.
- **O3.** How will the service and shops transition to the new signature: a coordinated cutover or a compatibility
  period? The signature owners and shop-support must decide; the answer affects R1 and R2.
````

### Message to the user

ADR-0008 proposes the signature change. ADR-0003 remains accepted and unchanged until the new record is accepted.

The timestamp alone does not reject a replay: shops also need a freshness check. What age and clock-skew limits should they use? Should the HMAC use the exact timestamp header bytes, and how should the service and shops coordinate the transition?

The chart's key length is governed by ADR-0004 R3. What length and upgrade behavior should the platform team choose? A change to that accepted rule needs a separate proposed ADR. ADR-0003 R3 and ADR-0004 R2 continue to govern shop keys and chart upgrades.
