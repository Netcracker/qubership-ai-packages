## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed delivery

## Status

Proposed

## Context

The payload of an event changes over time. A shop's server was down overnight last week, and the shop missed 2100
events.

## Decision

We will mark each webhook with the version of its payload and retry unsuccessful deliveries for up to 24 hours.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If the first attempt gets no 2xx response, the service retries the delivery 5 minutes after
  the first attempt. After each retry that gets no 2xx response, the service retries again 30 minutes after that
  retry. The service stops retrying on success. If the delivery has yet to succeed 24 hours after the first attempt,
  the service marks it as failed and stops retrying.
- **R3** (`delivery`). An attempt that takes longer than 10 seconds counts as an attempt that gets no 2xx response.

### Alternatives considered

- **A1. Retry after 1, 2, 4, 8, and 16 minutes and give up after the last retry.** R2 replaces this schedule. The
  retries ended well before the shop's server came back online.

## Consequences

Negative:

- During a prolonged outage, the service keeps pending events in the outbox longer under R2. This gives the shop
  time to recover overnight.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed delivery](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. During an outage, the help desk needs to distinguish a
delivery that the service can still retry from one that has failed.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state. The states are
  `delivered`, `retrying`, and `failed`.
- **R2** (`console`). The console shows `retrying` from the first unsuccessful attempt until the delivery succeeds
  or the service marks it as failed under ADR-0005 R2.

## Consequences

Negative:

- During a prolonged outage, a shop may see `retrying` for up to 24 hours under R2 before it gets a final answer.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed delivery](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoints registered. For each new event, the service repeats the retries under
ADR-0005 R2.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). The service switches off an endpoint when it marks 3 events in a row as failed for that
  endpoint.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off and lets the shop
  switch it on again.

### Justification

A single event can fail during a temporary outage. R1 gives the shop more chances to receive an event before the
service switches off its endpoint.

## Consequences

Negative:

- The service can keep retrying deliveries to a closed shop for a full day before the first event counts toward R1.
  This gives a shop that is offline overnight time to recover.
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-versioned-file.md

````markdown
# Read webhook endpoints from a versioned file

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md). ADR-0008 R6 replaces ADR-0001 R1.

## Context

Operators configure endpoints in environment variables. With 40 shops, operators have trouble reading the
configuration. A typo in `enabled` once kept an endpoint running for a week.

### Goals

- **G1**. Let operators review and edit the endpoints for all shops in one place.
- **G2**. Catch mistakes that could leave an endpoint active against the operator's intent.

## Decision

We will read the endpoints from `webhooks.json` at startup and use the file's version to identify changes that
require operators to revise existing files.

### Terms

- **Stops startup** means the service exits before it sends any webhook. The configuration reader meets this
  requirement by returning an error to the startup code.

### Rules

#### Reading the file

- **R1** (`config`). At startup, the service reads the endpoint configuration from `webhooks.json`. If the file is
  missing or unreadable, the service stops startup. On upgrade, the service requires the file even when the
  environment still contains endpoint settings.
- **R2** (`config`). The service accepts only the whole number `1` as the `version` of `webhooks.json`. A missing
  `version` or any other value stops startup.
- **R3** (`config`). The service validates `webhooks.json` against `internal/config/webhooks.schema.json` and stops
  startup if the file fails validation. If the file contains an unknown member at any level, the error names that
  member.
- **R4** (`config`). The service treats an endpoint in `webhooks.json` as enabled when the operator omits `enabled`.

#### Changing the format

- **R5** (`config`). Adding an optional member to `internal/config/webhooks.schema.json` keeps the file format's
  version. Removing a member or changing its meaning raises the version.

#### Selecting recipients

- **R6** (`delivery`). The service sends each parcel event to every endpoint registered for that parcel. For an
  endpoint in `webhooks.json`, the service sends the event only if the endpoint is enabled and its `events` list
  includes the event type.

### Justification

A single file lets operators review each shop's settings together (G1). Naming an unknown member gives the operator
the exact spelling to check before the service starts sending webhooks (R3, G2).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** R1 rules out this option. Operators already struggle to
  review the settings for 40 shops (G1).

## Consequences

Negative:

- Operators who use environment variables must create `webhooks.json` before upgrading (R1). The service can then
  validate the entire configuration before sending any webhooks.
- An older service stops startup if an operator adds an optional member that its schema lacks, even when the
  version stays the same (R3, R5). Operators can upgrade the service before adding the member.

Follow-ups:

- On acceptance, add the replacement of ADR-0001 R1 by ADR-0008 R6 to the related ADRs in ADR-0001.

## Open points

- **O1.** Should the service require `webhooks.json` on upgrade, as R1 assumes, or read the environment variables
  when the file is missing? The service team decides.
- **O2.** Should the service stop startup on every schema violation, as R3 assumes, or skip an invalid endpoint
  when the violation concerns only that endpoint? The service team decides. R2 and the unknown-member check in R3
  apply in either case.
- **O3.** Should `enabled` and `events` limit delivery as R6 assumes, or should the service send every event to
  every registered endpoint regardless of those settings? The service team decides whether to replace ADR-0001 R1.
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

I updated ADR-0005 R2 in place, removed the 31-minute limit from ADR-0006 R2, and revised ADR-0007’s rationale. Three events can fail at nearly the same time, so three failures alone establish no minimum outage longer than one delivery’s retry period.

I checked the rewrites against the originals myself. Who should review them independently?

| Record | Original facts and where they appear |
| --- | --- |
| ADR-0005 | Payload changes, version header, and 10-second timeout retained. The old retry schedule moved to the rejected alternative. The overnight outage and 2100 missed events explain the new schedule. |
| ADR-0006 | Help desk question, 30-day list, three states, and start of `retrying` retained. The end of `retrying` now follows ADR-0005 R2. |
| ADR-0007 | Closed shops, repeated retries, three consecutive failures, switch-off time, and reactivation retained. The half-hour estimate and the claim about minimum outage length were removed. |

ADR-0008 is proposed. Three questions block acceptance. Should an upgrade require the file or fall back to environment variables? Should other schema errors stop startup or cause the service to skip an invalid endpoint? Should `enabled` and `events` limit delivery? I assumed they do, which requires replacing ADR-0001 R1. The accepted record stays in force until the replacement is accepted.

I propose a separate ADR for the endpoint check. It governs when the service can use an endpoint, independently of the file format. Should I draft it with `GET <url>/ping` and a required response of `{"status":"ok","uptime":<seconds>}`? If the check fails, should the service stop startup or keep that endpoint inactive and retry the check? The record would also need to address delivery under ADR-0001 R1.

## Request 2

### File: docs/adr/0008-sign-each-webhook-with-hmac-sha256-and-a-timestamp.md

````markdown
# Sign each webhook with HMAC-SHA256 and a timestamp

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md). ADR-0008 R1 adds a timestamp
  header. ADR-0008 R2 replaces ADR-0003 R2.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to a
shop eight days after the original delivery. The signature still verified because it covered only the request body.

### Goals

- **G1**. Meet the auditor's requirement.
- **G2**. Give shops a way to reject a replay of an old webhook.

## Decision

We will sign the timestamp and request body of each webhook with HMAC-SHA256.

### Rules

#### Timestamp and signature

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the time of the delivery attempt as a decimal
  integer in seconds since January 1, 1970, at 00:00:00 UTC.
- **R2** (`signing`). The service computes HMAC-SHA256 over the bytes of the `X-Parcel-Timestamp` value followed
  by one ASCII dot (`.`) and the request body bytes. The service encodes the result in lowercase hexadecimal.

### Implementation notes

Adds no requirement. For the HMAC calculation in R2, see [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104).

### Justification

HMAC-SHA256 meets the auditor's requirement (R2, G1). Signing the timestamp lets a shop check the age of the
webhook. Changing the timestamp on a recorded request invalidates its signature (R1, R2, G2).

### Alternatives considered

- **A1. Add the timestamp and keep HMAC-SHA1.** Shops would have less code to change and could reject old
  webhooks by age. R2 rules out this option because the auditor rejects SHA-1 (G1).
- **A2. Keep signing only the request body with HMAC-SHA1.** R2 replaces this approach. A shop that verifies the
  signature alone would accept the recorded request from November again (G2).

## Consequences

Negative:

- Every shop must update its verification code. A verifier that computes the old signature rejects webhooks
  signed under R2. Shops need the new calculation to check the timestamp and meet the auditor's requirement.

Follow-ups:

- `@shop-support` tells every shop how to update its webhook verifier.
- The platform team proposes a replacement for the generated key length in ADR-0004 R3.
- On acceptance, add the relation to ADR-0008 R1 and ADR-0008 R2 under Related ADRs in ADR-0003.

## Open points

- **O1.** Should each retry get the time of its own attempt, as R1 assumes, or should every attempt carry the
  time of the first attempt? The service team decides. The choice affects R1 and the signed bytes in R2.
````

### Message to the user

ADR-0008 is proposed. ADR-0003 R2 governs signing until the team accepts its replacement. Should retries get a fresh timestamp, as drafted, or reuse the first attempt’s timestamp? That choice blocks acceptance.

A recorded webhook still passes signature verification with its original timestamp. To reject the eight-day replay, shops need to check its age. Who sets the maximum age and allowed clock skew, and what limits should shops use?

The existing rules cover the separate keys for each shop and their retention on chart upgrades. [ADR-0003 R3](docs/adr/0003-sign-each-webhook.md) · [ADR-0004 R2](docs/adr/0004-generate-keys-in-the-chart.md)

I propose a separate ADR for the platform team’s change to ADR-0004 R3. What length should the chart generate, and should existing installations keep their keys or rotate them? Rotation would also require replacing ADR-0004 R2.
