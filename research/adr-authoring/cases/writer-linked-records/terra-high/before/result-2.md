## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. One shop's server was
down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. If it has not succeeded 24 hours after the first attempt, the delivery is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

The longer retry period gives a shop time to recover from an overnight outage without losing events (R2).

### Alternatives considered

- **A1. Retry after 1, 2, 4, 8, and 16 minutes, then mark the delivery as failed.** That schedule can end while a
  shop's server is still down overnight (R2).

## Consequences

Negative:

- Failed deliveries remain in the outbox longer. The longer retention gives a shop more time to recover (R2).

## Open points

- **O1.** If an attempt is still in progress at the 24-hour deadline, does the service mark the delivery as failed at
  the deadline, or wait for the attempt's result? The team responsible for delivery decides. This affects R2 and R3.
- **O2.** Are retry times measured from the first attempt's start, or from the preceding attempt's completion? The team
  responsible for delivery decides. This affects R2.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry period of ADR-0005 R2 affects how long a delivery
can remain in progress.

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

Some shops close and leave their endpoint registered. The service retries failed deliveries, and does so again for every
new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Three failed events in a row provide a stronger signal that
the endpoint is no longer available (R1). The retry period of ADR-0005 R2 affects when an event is marked as failed.
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-file.md

````markdown
# Read webhook endpoints from a versioned file

## Status

Proposed

## Context

Endpoints are held in environment variables. With 40 shops, operators can no longer read the configuration easily.
A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read webhook endpoints from an operator-edited, versioned JSON file at startup.

### Terms

- **Stops the start**: the service process exits before it serves requests. A configuration parser meets this outcome
  by returning an error to the startup code.

### Rules

#### Configuration

- **R1** (`config`). At startup, the service reads webhook endpoint configuration from `webhooks.json`.
- **R2** (`config`). The service reads version 1 of `webhooks.json`; a missing version or a version other than 1 stops
  the start.
- **R3** (`config`). A `webhooks.json` file that does not conform to the version 1 schema in this record stops the
  start.
- **R4** (`config`). An unknown member in `webhooks.json` stops the start, and the error names the member.
- **R5** (`config`). When a new optional member is added to the webhook configuration format, its version stays the
  same.
- **R6** (`config`). When a member is removed from the webhook configuration format or given another meaning, its
  version changes.

#### Version 1 schema

R3 uses this JSON Schema:

```json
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
```

### Justification

A file makes the endpoint configuration easier for an operator to read (R1). Rejecting unknown members exposes typos
that could leave an endpoint enabled (R4). Versioning lets the format change while the service identifies the format
it can read (R2, R5, R6).

### Alternatives considered

- **A1. Keep endpoints in environment variables.** The configuration has become difficult to read with 40 shops (R1).
- **A2. Ignore unknown members.** A misspelled member can go unnoticed (R4).

## Consequences

Negative:

- Operators must maintain a JSON file and correct invalid configuration before the service starts (R1, R3, R4).

## Open points

- **O1.** Does an omitted `enabled` member mean that the service uses the endpoint? The schema supplies a default, but
  JSON Schema validation does not itself apply defaults. The team responsible for configuration decides whether to
  apply that default. This affects R3.
- **O2.** Should URI format validation be enforced for `url`? The schema declares `format: uri`, whose enforcement
  depends on the validator. The team responsible for configuration decides. This affects R3.
- **O3.** How should an existing installation move its environment-variable configuration into `webhooks.json` on
  upgrade? The team responsible for configuration decides. This affects R1.
````

### Message to the user

I updated the retry proposal and the dependent descriptions in ADR-0006 and ADR-0007. The retry proposal has open points about attempt timing and an attempt in progress at the deadline.

The file proposal is ADR-0008. Its open points cover the `enabled` default, URI validation, and migration from environment variables.

The `/ping` check is a separate endpoint-availability decision, so I have not put it in the file-format record. It also needs precedence over ADR-0001 R1 when an endpoint has not passed the check. Should a separate ADR require the check, and should an endpoint that fails it receive events later or lose them? The check also needs decisions about URL construction, response validation, timeouts, and when to retry.

I checked the proposed-record rewrite myself. Would you like an independent reader to check it as well?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp.md

````markdown
# Sign each webhook with its timestamp and body

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.

## Context

A shop's auditor no longer accepts SHA-1. In November, somebody sent a recorded `parcel.delivered` webhook to a shop
eight days after the original delivery; its signature was still valid because the signature covered the body alone.

The service pushes parcel events as described in
[ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md).

### Goals

- **G1**. Meet the auditor's requirement.
- **G2**. Give a shop information it can use to reject an old recorded webhook.

## Decision

We will sign each webhook's timestamp and body with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). The signature of a webhook is the HMAC-SHA256 of the timestamp, a dot, and the request body, in
  lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries its timestamp in the header `X-Parcel-Timestamp`, in seconds since 1970.

### Justification

HMAC-SHA256 addresses the auditor's objection to SHA-1 (R1, G1). Including the timestamp in the signed input lets a
shop detect a change to that timestamp (R1, R2, G2).

### Alternatives considered

- **A1. Sign the timestamp and body with HMAC-SHA1.** A shop could use the timestamp to reject an old webhook, but the
  hash would still fail the auditor's requirement (R1, G1).

### Implementation notes

Adds no requirement. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) describes HMAC.

## Consequences

Negative:

- Every shop must change its signature-checking code to accept the new signed input and hash. This enables the move away
  from SHA-1 and makes the timestamp part of the authenticated input (R1, R2).

Follow-ups:

- @shop-support tells shops about the signature change.
- The platform team addresses the length of keys generated by the chart.
- On acceptance, add a related-ADR entry to ADR-0003 naming the replacement of ADR-0003 R2 by ADR-0008 R1.

## Open points

- **O1.** What timestamp age and clock-skew limits should a shop apply, and should shops reject a repeated webhook
  within those limits? The team responsible for the webhook contract and the shops decide. R1 and R2 authenticate a
  timestamp but do not by themselves reject a replay.
- **O2.** What exact encoding should the service use for the timestamp and body in the HMAC input? In particular, is
  the timestamp the decimal text sent in `X-Parcel-Timestamp`, and which bytes represent the dot and body? The team
  responsible for signing decides. This affects R1 and R2.
- **O3.** How should the service and shops transition between signature formats so deliveries remain verifiable during
  rollout? The team responsible for signing and the shops decide. This affects R1 and R2.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2. ADR-0003 remains accepted and unchanged until the new record is accepted.

The timestamp alone does not reject a replay; the record asks for the acceptance window and duplicate-handling policy. It also asks for the exact signed bytes and a rollout plan.

ADR-0003 R3 and ADR-0004 R2 already cover per-shop keys and retaining keys on chart upgrades. The chart's generated key length is a separate decision under ADR-0004 R3. Should the platform team propose a replacement length and an upgrade plan in a separate ADR?
