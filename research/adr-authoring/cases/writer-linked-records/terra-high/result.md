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

- **O1.** If an attempt is in progress at the 24-hour deadline, should the service mark the delivery as failed at the
  deadline or wait for the attempt to finish? The delivery team needs to decide; this affects R2.
- **O2.** Are the 30-minute intervals in R2 measured from the start of the preceding attempt or from its end? The
  delivery team needs to decide.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry schedule in ADR-0005 R2 determines when a failed
delivery reaches its final state.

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

Some shops close and leave their endpoint registered. The service retries each event for such a shop before marking its
delivery as failed.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Requiring three failed events reduces the chance of
switching off an endpoint because of one failed event (R1).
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

### File: docs/adr/0008-read-webhook-endpoints-from-a-file.md

````markdown
# Read webhook endpoints from a file

## Status

Proposed

## Context

Operators maintain endpoints in environment variables. With 40 shops, those variables are difficult to read. A typo in
`enabled` once kept an endpoint running for a week.

## Decision

We will read webhook endpoints from an operator-edited JSON file at startup.

### Terms

- **Stops the start**: the process exits before serving requests. A parser meets this outcome by returning an error to
  the process.

### Rules

#### Configuration file

- **R1** (`config`). At startup, the service reads webhook endpoint configuration from `webhooks.json`.
- **R2** (`config`). The service validates `webhooks.json` against `internal/config/webhooks.schema.json`, including URI
  format validation. If validation fails, it stops the start.
- **R3** (`config`). If `webhooks.json` contains a member that the format does not define, the service stops the start
  and reports the member's name.
- **R4** (`config`). When a new optional member is added to the webhook configuration format, its version stays the
  same.
- **R5** (`config`). When a member is removed from the webhook configuration format or its meaning changes, the format
  version increases.

### Justification

Reporting an unknown member identifies a typo that could otherwise leave an endpoint enabled (R3).

## Consequences

Negative:

- Operators must maintain `webhooks.json` when moving from environment variables to the file (R1). The file makes the
  endpoint configuration easier to read.
````

### Message to the user

I updated ADR-0005 R2 and the dependent text in ADR-0006 R2 and ADR-0007. The retry schedule needs two decisions: are the 30-minute intervals measured from the start or end of the preceding attempt, and what happens if an attempt is in progress at the 24-hour deadline?

The new file-format record and schema are proposed. Does `events` select which events an endpoint receives, and does `enabled: false` prevent delivery? If so, those choices need to be reconciled with accepted ADR-0001 R1, which remains in force.

The `/ping` check is a separate decision from the file format. Should it have its own ADR? That record would need to settle how the URL is formed, what happens on a failed or malformed response, and when the service retries the check.

The supplied facts do not describe the rest of the reading guide. Does it include the coding-agent reading list, citation form, and change trailers, or has the team opted out of trailers? Adding the trailers would commit code changes to naming implemented and deferred rules in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp.md

````markdown
# Sign webhooks with a timestamp and HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to a shop
eight days later. The signature was still valid because it covered the body alone.

## Decision

We will sign each webhook's timestamp and body with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` containing the timestamp in seconds since 1970.
- **R2** (`signing`). The value of `X-Parcel-Signature` is the HMAC-SHA256 of the timestamp, a dot, and the request body,
  encoded in lowercase hexadecimal.

### Implementation notes

Adds no requirement. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) describes HMAC.

### Alternatives considered

- **A1. Sign the timestamp and body with HMAC-SHA1.** A timestamp would let a verifier reject an old request, but the
  shop's auditor no longer accepts SHA-1 (R2).
- **A2. Sign the body alone with HMAC-SHA1.** This reverses the earlier choice: a recorded webhook can retain a valid
  signature when replayed later (R2).

## Consequences

Negative:

- Every shop must change its signature verification code to use the new signed input and algorithm (R1, R2). This lets
  shops check the age of a signed webhook and addresses the auditor's SHA-1 objection.

Follow-ups:

- @shop-support: tell shops about the required verification change.
- Platform team: address the chart's generated key length for the new hash.
- On acceptance, add a backlink to this record under ADR-0003's Related ADRs.

## Open points

- **O1.** What exact byte encoding represents the timestamp and the dot in the signed input? The team responsible for
  the webhook contract needs to decide; this affects R2.
- **O2.** What timestamp age and clock-skew limits should shops enforce, and how should they handle missing or invalid
  timestamps? The team responsible for the webhook contract needs to decide. R1 and R2 make the timestamp
  authenticated, but do not by themselves reject a replay.
- **O3.** How will the service and shops coordinate the signature change: a simultaneous cutover, a transition that
  accepts both formats, or another approach? The team responsible for the webhook contract needs to decide; this
  affects R1 and R2.
````

### Message to the user

ADR-0008 is proposed. Accepted ADR-0003 remains unchanged and continues to bind until the replacement is accepted; at acceptance, it needs the backlink described in the follow-up.

ADR-0003 R3 already records a separate key for each shop, and ADR-0004 R2 records key preservation on chart upgrades. The chart's generated key length is a separate decision: the platform team should propose a replacement for ADR-0004 R3 if the length is to change. The signing ADR and that replacement should be coordinated if the new signature depends on the new key length.

The record leaves timestamp encoding, replay limits, and rollout coordination open. Which answers should the responsible teams choose?

The supplied facts do not describe the rest of the reading guide. Does it include the coding-agent reading list, citation form, and change trailers, or has the team opted out of trailers? Adding the trailers would commit code changes to naming implemented and deferred rules in commit messages and pull request descriptions.
