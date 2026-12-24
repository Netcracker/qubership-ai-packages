## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time. Last week, a shop's server was down all night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a failed delivery for up to 24 hours.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If the first attempt gets no 2xx response, the service retries the delivery 5 minutes after
  that attempt. It retries every 30 minutes after the first retry until the delivery succeeds or the deadline passes.
  If the delivery has yet to succeed 24 hours after the first attempt, the service marks it as failed and stops
  retrying.
- **R3** (`delivery`). An attempt that takes longer than 10 seconds counts as an attempt that gets no 2xx response.

### Justification

The longer retry period gives a shop time to restore service after an overnight outage (R2).

### Alternatives considered

- **A1. Retry after 1, 2, 4, 8, and 16 minutes, each delay measured from the preceding attempt.** R2 replaces this
  schedule. The last retry came 31 minutes after the first attempt, well before the shop's server recovered.

## Consequences

Negative:

- During a prolonged outage, the service makes more attempts per delivery and holds pending events longer (R2).
  The extra attempts give the shop more chances to receive each event after it recovers.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The help desk needs to distinguish a delivery that can
still succeed from one that has failed.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). The console shows `retrying` from the first failed attempt until the delivery succeeds or the
  service marks it as failed under ADR-0005 R2.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoint registered. The service keeps trying to deliver each new event to those
endpoints.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). The service switches off an endpoint when it marks 3 consecutive events as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time the service switched it off and lets
  the shop switch it on again.

### Justification

A single event can fail during a temporary outage. Requiring 3 consecutive failures gives the shop more chances to
recover before the service switches off the endpoint (R1). The retry period for each event comes from ADR-0005 R2.
````

### File: docs/adr/0008-read-endpoints-from-webhooks-json.md

````markdown
# Read webhook endpoints from `webhooks.json` at startup

## Status

Proposed

## Context

Operators edit the endpoint configuration by hand. With 40 shops, they struggle to find a shop's settings among the
environment variables. A typo in `enabled` once kept an endpoint active for a week.

### Goals

- **G1**. Help operators find and edit a shop's endpoint settings.
- **G2**. Catch mistakes in those settings before the service sends webhooks.

## Decision

We will read webhook endpoints from `webhooks.json` at startup and check the file against a versioned JSON Schema.

### Terms

- **Stops startup**: the process exits before serving requests or sending webhooks. The configuration loader reports
  the error to the startup code.

### Rules

#### Loading the file

- **R1** (`config`). At startup, the service reads endpoint settings only from `webhooks.json`. If the service
  cannot read the file, the error stops startup.
- **R2** (`config`). The service checks `webhooks.json` against `internal/config/webhooks.schema.json`. A file that
  fails validation stops startup.
- **R3** (`config`). The service accepts only version 1 of `webhooks.json`. A missing `version`, a value that is
  not a whole number, or any other version stops startup.
- **R4** (`config`). An unknown member at the top level of `webhooks.json` or in an endpoint object stops startup.
  The error names the unknown member.

#### Changing the format

- **R5** (`config`). Adding an optional member to the format of `webhooks.json` keeps the same version.
- **R6** (`config`). Removing a member or changing its meaning requires a new version of `webhooks.json`.

### Implementation notes

Adds no requirement. For R1, copy each shop's endpoint settings from the environment into the file before upgrading
the service. For R2, enable URI validation in the JSON Schema validator.

### Justification

A single file lets an operator review each endpoint's settings together (G1, R1). Naming an unknown member helps
the operator find a typo before the service uses the endpoint (G2, R4).

### Alternatives considered

- **A1. Keep endpoint settings in environment variables.** R1 replaces this arrangement. Operators could no longer
  readily review the settings for 40 shops (G1).

## Consequences

Negative:

- An installation that supplies endpoint settings only through environment variables must migrate them before
  upgrading (R1). The migration gives operators one place to review the settings.
- A typo in one endpoint can stop startup for every shop (R4). This prevents the service from silently ignoring
  an operator's change.
- An older service can reject a file that uses a new optional member even when the version matches (R4, R5).

## Open points

- **O1.** Should the service team require the file on every installation, as R1 assumes, or allow an installation
  without the file to start with no endpoints?
- **O2.** Should the service team stop startup for every schema violation, as R2 assumes, or skip invalid endpoints
  when the file itself is valid?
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

I updated ADR-0005 R2 and the console rule in ADR-0006 R2. I also removed the obsolete timing assumptions from ADR-0007. Three deliveries can overlap, so their failures alone cannot establish how long an endpoint was down.

I put the supplied schema in `internal/config/webhooks.schema.json`. Two questions block acceptance of ADR-0008. Should a missing file stop startup or leave the service with no endpoints? Should an invalid endpoint stop startup or be skipped? The draft assumes startup stops in both cases.

I propose a separate ADR for **which endpoints receive each event**. It would cover the `events` filter, the `enabled` default, and the requirement to send `GET <url>/ping` and receive `{"status":"ok","uptime":<seconds>}` before using an endpoint. These choices affect delivery even when the file is valid. Should I draft that record?

If these conditions limit delivery to registered endpoints, the new record must replace ADR-0001 R1 when accepted. Until then, ADR-0001 R1 requires delivery to every registered endpoint. Should an endpoint count as registered only after it passes the check, or should the replacement rule explicitly exclude endpoints that fail it? Should the service retry a failed check, and if so, when?

I checked the revised records against the supplied originals. The version header, timeout, console history, and switch-off rules are all present. The old retry schedule appears in the alternatives, and the console now follows the delivery outcome. Who should independently review those changes?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-hmac-sha256.md

````markdown
# Sign each webhook's timestamp and body with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md).
  ADR-0008 R2 replaces ADR-0003 R2. ADR-0008 R1 adds the timestamp header.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to a
shop eight days after the original request. The signature still verified because it covered only the body.

### Goals

- **G1**. Meet the auditor's requirements.
- **G2**. Let a shop reject a replay of an old webhook even when the signature verifies.

## Decision

We will include a timestamp in each webhook and sign the timestamp and request body with HMAC-SHA256.

### Rules

#### Timestamp

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the time the service signs the request,
  expressed as whole seconds since 1970-01-01 00:00:00 UTC in decimal digits.

#### Signature

- **R2** (`signing`). The service sets `X-Parcel-Signature` to the lowercase hexadecimal HMAC-SHA256 of the bytes
  of `X-Parcel-Timestamp`, followed by one ASCII dot (`.`), followed by the request body bytes. The service uses
  the signing key of the destination shop.

### Implementation notes

Adds no requirement. For R2, use the timestamp value exactly as sent and the body bytes before any JSON parsing.
[Calculation of HMAC in RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)

### Justification

HMAC-SHA256 meets the auditor's requirement to move away from SHA-1 (G1, R2). Signing the timestamp prevents
someone who recorded a webhook from making it appear newer by editing the header (G2, R1, R2).

### Alternatives considered

- **A1. Keep the body-only HMAC-SHA1 signature from ADR-0003 R2.** R2 replaces this choice. The signature gave
  the shop no way to determine the age of the recorded request (G2). The auditor also rejected SHA-1 (G1).
- **A2. Add the timestamp and keep HMAC-SHA1.** Shops would only have to change the input to their signature
  checks. They could reject old requests by checking the signed timestamp (G2). R2 rules out this option because
  the auditor rejects SHA-1 (G1).

## Consequences

Negative:

- Every shop must update its signature check. A verifier that still computes HMAC-SHA1 over the body alone rejects
  the new signatures (R2). The change lets shops meet the audit requirement and check the age of a request.
- A recorded request can still pass the signature check when replayed with its original timestamp (R1, R2).
  Rejecting an old request also requires the shop to check its age.

Follow-ups:

- Have `@shop-support` notify every shop of the changes to signature verification.
- Have the platform team review the length of keys generated by the Helm chart and decide how to handle existing
  installations.
- On acceptance, add a backlink under **Related ADRs** in ADR-0003 stating that ADR-0008 R2 replaces ADR-0003 R2
  and ADR-0008 R1 adds the timestamp header.

## Open points

- **O1.** Should the service team use the signing time for each attempt, as R1 assumes, or reuse the timestamp of
  the first attempt on retries? The choice affects R1 and R2.
````

### Message to the user

ADR-0008 is proposed. ADR-0003 R2 governs signing until acceptance. At that point, ADR-0003 stays accepted and gains the backlink. The existing rules for shop-specific keys and chart upgrades already cover the isolation you described.

Should each retry get a fresh timestamp or reuse the first attempt's timestamp? The draft assumes a fresh timestamp. That choice blocks acceptance.

A signed timestamp lets shops detect an eight-day-old replay only if they check its age. What maximum age and clock tolerance should `@shop-support` communicate to shops?

HMAC-SHA256 can use a 20-byte key. What key length does the platform team require, and should existing installations retain or rotate their keys? I propose a separate chart ADR for any change to ADR-0004 R3 or ADR-0004 R2.
