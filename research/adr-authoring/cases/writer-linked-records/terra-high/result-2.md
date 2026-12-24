## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down. A shop's server was down for a
whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. When it has not succeeded 24 hours after the first attempt, the delivery is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry for about half an hour.** This was the earlier schedule. It did not cover the shop's overnight outage
  (R2).

## Open points

- **O1.** If an attempt is in progress at the 24-hour deadline, should the service wait for its result or mark the
  delivery as failed at the deadline? The delivery team decides; this affects R2.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry schedule is in ADR-0005 R2.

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

Some shops close and leave their endpoint registered. The service retries each failed delivery under ADR-0005 R2.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Requiring three failed events reduces the chance of
switching off an endpoint after one interruption (R1).
````

### File: docs/adr/0008-read-endpoints-from-a-webhook-config-file.md

````markdown
# Read endpoints from a webhook configuration file

## Status

Proposed

## Context

Endpoints are held in environment variables. With 40 shops, the variables are difficult to read. A typo in `enabled`
once kept an endpoint running for a week.

## Decision

We will read endpoint configuration from a versioned JSON file that the operator edits by hand.

### Terms

- **stops the start**: the service process exits before serving requests. A configuration parser meets this outcome by
  returning an error to the startup code.

### Rules

#### Configuration

- **R1** (`config`). At startup, the service reads endpoint configuration from `webhooks.json`.
- **R2** (`config`). The service accepts a webhook configuration file only if it conforms to
  `internal/config/webhooks.schema.json`; otherwise, it stops the start.
- **R3** (`config`). If a webhook configuration file contains an unknown member, the service stops the start and the
  error names the member.
- **R4** (`config`). The service reads version 1 of the webhook configuration format. Another version stops the start.
- **R5** (`config`). Adding an optional member to the webhook configuration format does not raise its version.
- **R6** (`config`). Removing a member from the webhook configuration format or changing its meaning raises its
  version.

### Justification

Naming an unknown member helps an operator find a typo that could otherwise leave an endpoint enabled (R3).

## Consequences

Negative:

- An older service can reject a file that uses an optional member added to the same format version (R3, R5).

## Open points

- **O1.** Should the service enforce the schema's `uri` format as well as its HTTPS pattern? The configuration
  decision owner decides; this affects R2.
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

I updated the retry schedule in ADR-0005 R2 and repaired the dependent references in ADR-0006 R2 and ADR-0007. The records remain proposed. ADR-0005 O1 asks how to handle an attempt still in progress at the 24-hour deadline.

I added the configuration record and its schema. ADR-0008 O1 asks whether URI format validation is enforced. An older service may reject a newly added optional member even though the format version stays the same.

The `GET <url>/ping` check is a separate endpoint-readiness decision, so I left it out of the configuration record. Should a separate ADR require it? That record would also need to settle how the URL is formed and what happens when the request fails or returns a different response.

I checked the preserved facts of the rewritten ADR-0005 myself: the version header and timeout remain, the retry schedule changed, and the original retry reason remains in the context. Would an independent reader also check the rewrite?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp-and-sha256.md

````markdown
# Sign webhooks with a timestamp and HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone sent a recorded `parcel.delivered` webhook to a shop
again eight days later. The signature still verified because it covered the body alone.

## Decision

We will sign each webhook with HMAC-SHA256 over its timestamp and request body.

### Rules

#### Signature

- **R1** (`signing`). The webhook signature is the HMAC-SHA256 of the timestamp, a dot, and the request body, in
  lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` containing its timestamp in seconds since
  1970-01-01 00:00:00 UTC.

### Implementation notes

Adds no requirement. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) describes HMAC.

### Alternatives considered

- **A1. Add the timestamp and keep HMAC-SHA1.** This would let shops make a smaller change and address the recorded
  webhook's age, but the auditor would still reject SHA-1 (R1).

## Consequences

Negative:

- Every shop must change its signature verification code to handle the new signature (R1, R2).

Follow-ups:

- @shop-support tells every shop about the signature change.
- When this record is accepted, add a related-ADR link to ADR-0003 naming the rule that ADR-0008 R1 replaces.

## Open points

- **O1.** What exact text encoding represents the timestamp in the header and in the signed input? The signing
  decision owner decides; this affects R1 and R2.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2. ADR-0003 remains accepted and unchanged until the new record is accepted. Its per-shop key rule and the chart's existing key-preservation rule continue to apply.

A signed timestamp alone does not reject a replay. Should a separate decision require shops to reject old timestamps, and if so, what age and clock-skew limits should apply?

The notes say the chart's generated key length does not fit the new hash, but do not establish the required length or upgrade behavior. What length should the platform team choose, and how should existing keys be handled? A change to ADR-0004 R3 needs a separate record.
