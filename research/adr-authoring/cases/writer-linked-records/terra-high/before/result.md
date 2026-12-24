## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. Last week, a shop's
server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. If it has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

The longer retry period gives a shop time to recover from an overnight outage without losing its events (R2).

## Consequences

Negative:

- Failed deliveries remain in the outbox for longer, increasing storage use while giving shops more time to recover
  from an outage (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The retry period of ADR-0005 R2 can last 24 hours after
the first attempt.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until the retries of ADR-0005 R2 end, at
  most 24 hours.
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

A single failed event can be a restart of the shop's server. Three events in a row can fail while their retry periods
overlap, so R1 does not by itself establish how long an endpoint has been unavailable.
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-file.md

````markdown
# Read webhook endpoints from a versioned file

## Status

Proposed

## Context

The endpoints are held in environment variables. With 40 shops, operators can no longer read them easily. A typo in
`enabled` once kept an endpoint running for a week.

## Decision

We will read webhook endpoints at startup from an operator-edited, versioned JSON file.

### Terms

- **Stops the start**: the process exits before serving a request. A parser meets this outcome by returning an error to
  the startup code.

### Rules

#### File

- **R1** (`config`). At startup, the service reads webhook endpoints from `webhooks.json`.
- **R2** (`config`). The service accepts a `webhooks.json` file only if it conforms to the following JSON Schema.
  Otherwise, it stops the start.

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

- **R3** (`config`). When `webhooks.json` contains an unknown member, the service stops the start and names the member
  in the error.
- **R4** (`config`). When `enabled` is absent from an endpoint in `webhooks.json`, the service treats that endpoint as
  enabled.

#### Format versions

- **R5** (`config`). Adding an optional member to the webhook configuration format does not change its version.
- **R6** (`config`). Removing a member from the webhook configuration format or changing a member's meaning changes
  its version.

### Justification

A file makes the endpoints easier for operators to inspect (R1). Rejecting unknown members exposes typos such as the
one in `enabled` before the service starts (R2, R3). The version distinguishes incompatible changes to the format
(R5, R6).

## Consequences

Negative:

- An older service stops at startup if its configuration contains an optional member added to the same format version.
  This makes unknown members visible to operators (R2, R3, R5).

## Open points

- **O1.** Should the delivery team treat an endpoint with `enabled: false` as unregistered for the delivery obligation
  in ADR-0001 R1, or should that obligation be replaced with a rule that explicitly excludes disabled endpoints?
  This affects R4 and the use of the endpoint configuration.
- **O2.** Should the configuration team require JSON Schema `format` validation for `url`, or rely on the HTTPS pattern?
  This affects R2.
````

### Message to the user

I updated ADR-0005 R2 and the dependent timing in ADR-0006 R2. I also corrected ADR-0007’s explanation: three failed events can have overlapping retry periods, so their failure does not establish how long the endpoint was unavailable.

The endpoint file is in ADR-0008. The proposed records do not bind changes until accepted. ADR-0008 has open points about disabled endpoints and URI validation.

The ping check is a separate endpoint-availability decision. It can delay delivery under the unconditional obligation in ADR-0001 R1, so it needs a separate record that settles the replacement for that rule. Should the service wait indefinitely for a successful ping, or should it use a timeout and report failure? What should happen if the endpoint later stops answering?

Who should independently check the ADR-0005 rewrite against the original? I checked the retained facts myself: the version header and timeout remain, the retry schedule changes, and the context now includes the overnight outage.

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp.md

````markdown
# Sign each webhook with its timestamp and body

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2;
  ADR-0008 R2 adds the timestamp header to ADR-0003.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone sent a recorded `parcel.delivered` webhook to a shop
a second time, eight days later. Its signature was still valid because the signature covered the body alone.

[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) specifies HMAC.

## Decision

We will sign each webhook with HMAC-SHA256 over its timestamp and request body.

### Rules

#### Signature

- **R1** (`signing`). The signature of a webhook is the HMAC-SHA256 of the timestamp header value, a dot, and the
  request body, in that order, encoded as lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the timestamp in seconds since 1970-01-01
  00:00:00 UTC.

### Justification

HMAC-SHA256 addresses the auditor's objection to SHA-1 (R1). Including the timestamp in the signature lets a shop
detect a change to the timestamp when it verifies the signature (R1, R2). A timestamp alone does not reject a replay;
the shop also needs a freshness check.

### Alternatives considered

- **A1. Sign the timestamp and body with HMAC-SHA1.** Including the timestamp would let a shop check freshness, but
  SHA-1 would still fail the auditor's requirement. R1 excludes this alternative.

## Consequences

Negative:

- Every shop must change its signature verification code to accept the new signature. The change addresses the
  auditor's objection and permits a shop to check freshness.
- The signature format changes for existing shops. A rollout needs coordination with them so that they can continue
  verifying webhooks.

Follow-ups:

- @shop-support tells shops about the verification change.
- The platform team settles the generated key length in a separate record.
- When this record is accepted, add a related-record line to ADR-0003 naming the replacement and addition.

## Open points

- **O1.** What freshness window should shops use when verifying a webhook, and how should they handle clock skew?
  Should the service publish a required window or leave the choice to each shop? The signing team and shop
  representatives decide; the answer affects R2 and the verification contract.
- **O2.** What timestamp representation is signed: a decimal integer in seconds with no leading zeroes, or another
  representation? The signing team decides; the answer affects R1 and R2.
- **O3.** How will the service and shops transition to the new signature: a coordinated cutover or a period supporting
  both formats? The signing team and shop representatives decide; the answer affects R1.
````

### Message to the user

ADR-0008 proposes the signature change. ADR-0003 remains accepted and unchanged until the new record is accepted; its per-shop key rule continues to apply.

The timestamp makes freshness checks possible, but it does not prevent replay on its own. The freshness window, timestamp representation, and rollout remain open.

The chart’s generated key length is governed by ADR-0004 R3. What length should the platform team choose, and should `signingKeyBytes` continue to override it? That change needs a separate record replacing ADR-0004 R3. The existing per-shop key and chart-upgrade rules continue to apply.

ADR-0001 was supplied as background; I have not linked it because the signature decision does not depend on its delivery rule.
