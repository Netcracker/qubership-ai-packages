## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. During an overnight
outage last week, one shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and every
  30 minutes thereafter. If it has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

## Open points

- **O1.** If an attempt is in progress at the 24-hour deadline, should the service wait for its result or mark the
  delivery as failed at the deadline? The delivery team needs to decide; this affects R2.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry schedule in ADR-0005 R2 affects when the answer is
final.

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

## Context

Some shops close and leave their endpoint registered. The service retries failed deliveries for each new event of such a
shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can result from an outage of the shop's server. Requiring three consecutive failed events avoids
switching off an endpoint after one failed event (R1).
````

### File: docs/adr/0008-read-webhook-configuration-from-a-file.md

````markdown
# Read webhook configuration from a file

## Status

Proposed

## Context

Endpoints are held in environment variables. With 40 shops, operators can no longer read the configuration easily. A typo
in `enabled` once kept an endpoint running for a week.

## Decision

We will read webhook configuration from a versioned JSON file that an operator edits.

### Terms

- **Stops the start**: the service exits before it serves requests. A configuration parser meets this outcome by
  returning an error to the startup code.

### Rules

#### Configuration

- **R1** (`config`). At startup, the service reads webhook configuration from `webhooks.json`.
- **R2** (`config`). A webhook configuration file conforms to `schemas/webhooks.schema.json`; a file that does not
  conform stops the start.
- **R3** (`config`). When a webhook configuration file contains an unknown member, the service stops the start and
  reports the member's name.
- **R4** (`config`). When an endpoint in a webhook configuration file omits `enabled`, the service treats it as
  `true`.

#### Format versions

- **R5** (`config`). The service reads version 1 of the webhook configuration format. A missing version or a version
  other than 1 stops the start.
- **R6** (`config`). Adding an optional member to the webhook configuration format leaves its version unchanged.
  Removing a member or changing its meaning increases the version.

## Consequences

Negative:

- An older service can stop at startup when a file contains an optional member added to the same format version
  (R3, R6). This makes unknown members visible to operators.

## Open points

- **O1.** How should operators roll out a new optional member when older service versions reject unknown members:
  upgrade all service instances before editing the file, or use another rollout procedure? The configuration team
  needs to decide; this affects R3 and R6.
- **O2.** Should `events` select which events each endpoint receives, and should `enabled: false` prevent delivery?
  If so, how should those choices replace ADR-0001 R1? The delivery and configuration teams need to decide; this
  affects R2 and R4.
````

### File: schemas/webhooks.schema.json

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

I updated ADR-0005 R2 and the dependent statements in ADR-0006 R2 and ADR-0007. The file format is in ADR-0008 and its schema. Both ADR-0005 and ADR-0008 have open points that block acceptance.

The proposed `GET <url>/ping` check is a separate decision about when an endpoint may receive deliveries. It can conflict with the accepted delivery requirement in ADR-0001 R1, so it needs a separate ADR that replaces the affected rule. What should happen when the ping fails, times out, or returns another response, and when should the service try again? Should that ADR also settle how `enabled` and `events` affect delivery?

Please also map `schemas/webhooks.schema.json` to the `config` layer in the reading guide. The guide's full contents were not supplied, so I cannot provide a full replacement for it.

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

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to a shop
eight days later. The signature remained valid because it covered the body alone.

[Confirmation]

## Decision

We will sign each webhook with HMAC-SHA256 over its timestamp and body.

### Rules

#### Signature

- **R1** (`signing`). The signature is the HMAC-SHA256 of the timestamp, a dot, and the request body, in lowercase
  hexadecimal.
- **R2** (`signing`). Each webhook carries its timestamp in the `X-Parcel-Timestamp` header, in seconds since
  1970-01-01 00:00:00 UTC.

### Implementation notes

Adds no requirement. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) describes HMAC.

### Alternatives considered

- **A1. Add the timestamp and keep HMAC-SHA1.** Including a timestamp can support a freshness check, but SHA-1 would
  still fail the auditor's requirement. R1 selects HMAC-SHA256.

## Consequences

Negative:

- Every shop must change its signature verification code to accept signatures produced under R1.

Follow-ups:

- Have @shop-support tell shops about the signature change.
- Have the platform team settle the generated key length and record any change to ADR-0004 R3.
- When this record is accepted, add the replacement relation to ADR-0003.

## Open points

- **O1.** What timestamp age and clock-skew limits should shops use to reject replays, and who decides them? Signing a
  timestamp alone does not reject a replay. The answer affects how shops use R1 and R2.
- **O2.** How is the timestamp encoded for the header and the signed input, and is a retry signed with its original
  timestamp or a new one? The signing team needs to decide; this affects R1 and R2.
- **O3.** What key length should the chart generate for HMAC-SHA256? The platform team needs to decide whether to
  replace ADR-0004 R3 and how existing installations retain their keys.
````

### Message to the user

ADR-0008 is proposed and replaces ADR-0003 R2 only when accepted. ADR-0003 remains unchanged until then; its existing requirements for the signature header and separate shop keys still apply.

The timestamp must be checked for freshness to reject an old replay. What age and clock-skew limits should shops use? Please also settle the timestamp encoding and retry behavior in ADR-0008 O2.

The platform team needs to choose the chart's generated key length. A change to ADR-0004 R3 needs its own proposed record because ADR-0004 is accepted. How should the upgrade preserve existing shop keys while adopting the new length?
