## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. In December 2026,
one shop's server was down all night. The shop lost 2100 events.

### Goals

- **G1**. Give a shop time to recover from an overnight outage and still receive its events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If a delivery gets no 2xx response, the service retries it 5 minutes after the first attempt
  and every 30 minutes after that until it succeeds or the service marks it as failed. If the delivery has yet to
  succeed 24 hours after the first attempt, the service marks it as failed and stops retrying.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx response.

### Justification

The previous schedule allowed 31 minutes for retries. A shop that recovered the next morning could miss every event
sent early in the outage. A full day gives the shop time to recover overnight (R2, G1).

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the preceding attempt, then mark the delivery as failed.** The
  retries could all end before the shop reopened the next morning (R2, G1).

## Consequences

Negative:

- A shop that stays offline can wait a full day for the service to mark a delivery as failed (R2). The longer wait
  gives the shop time to recover overnight (G1).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The help desk needs to distinguish a delivery that the
service is still retrying from one that has ended.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until the retries of ADR-0005 R2 end.

### Justification

Using the end of the retries as the cutoff lets the help desk see whether the service can still deliver the event
(R2). A separate time limit in the console could give the shop a final answer while the service was still retrying.

## Consequences

Negative:

- A shop may have to wait longer for a final answer in the console (R2). Until then, the help desk can see that the
  service is still retrying.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoint registered. The service exhausts the retries of ADR-0005 R2 for each new
event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. Waiting for three failures gives the shop more chances
to recover before the service switches off the endpoint (R1). The shop can restore delivery once its server is
available again (R2).

## Consequences

Negative:

- The service keeps trying to reach a closed shop until three events in a row fail (R1). The wait gives a shop with
  a temporary outage more chances to recover.
````

### File: docs/adr/0008-read-endpoints-from-webhooks-json.md

````markdown
# Read webhook endpoints from `webhooks.json` at startup

## Status

Proposed

## Context

Operators configure webhook endpoints in environment variables. With 40 shops, operators struggle to read the
configuration. A typo in `enabled` once kept an endpoint running for a week.

### Goals

- **G1**. Let an operator review the endpoints of all 40 shops and edit one by hand.
- **G2**. Catch a misspelled member before the service uses the configuration.

## Decision

We will read webhook endpoints from a versioned JSON file at startup and reject configurations that the service
cannot interpret.

### Terms

- **Stops startup**: the service exits before serving requests or sending webhooks. The configuration loader returns
  an error to the service entry point.
- **Unknown member**: a member of the root object or of an endpoint object whose name the schema for the file's
  version omits from that object's `properties`.

### Rules

#### Loading endpoints

- **R1** (`config`). At startup, the service reads webhook endpoints only from `webhooks.json` in
  `<configuration directory>`. A missing or unreadable file stops startup, including on upgrade from a release
  that used environment variables.
- **R2** (`config`). The service accepts only the whole number `1` as the value of `version` in `webhooks.json`.
  A missing `version` or any other value stops startup. The error identifies `webhooks.json`, `version`, and the
  accepted value `1`.
- **R3** (`config`). A version 1 `webhooks.json` must conform to
  [the version 1 webhook configuration schema](../../internal/config/webhooks-v1.schema.json), including the URI
  format check. A violation stops startup.
- **R4** (`config`). An unknown member in a version 1 `webhooks.json` stops startup. The error identifies
  `webhooks.json` and names the unknown member.
- **R5** (`config`). The service treats an endpoint in `webhooks.json` as enabled when `enabled` is absent or
  `true`. When `enabled` is `false`, the service excludes the endpoint from delivery.

#### Changing the format

- **R6** (`config`). Adding an optional member to the webhook configuration keeps the same `version`. Removing a
  member or changing its meaning requires a higher `version`, even when the change also adds an optional member.

### Implementation notes

Adds no requirement. Before upgrading, copy each shop's endpoint settings into `webhooks.json` and check the file
against the version 1 schema (R1, R3). Apply the default for `enabled` when loading the file. The schema's `default`
annotation alone leaves the input unchanged (R5).

### Justification

Keeping each shop's URL and event list together makes the configuration easier to review by hand (R1, R3, G1).
Naming an unknown member lets the operator find a typo such as `enabld` before the service applies the default for
`enabled` (R4, R5, G2).

A version check keeps the service from interpreting a file under the wrong rules (R2). Adding an optional member
lets an operator keep an existing file. Removing a member or changing its meaning can change how the service
interprets that file (R6).

### Alternatives considered

- **A1. Keep the endpoint settings in environment variables.** Operators already struggle to review the settings
  for 40 shops (R1, G1).

## Consequences

Negative:

- Operators must prepare `webhooks.json` before upgrading an installation that uses environment variables (R1).
  A single source lets them review all endpoints together (G1).
- An older service can reject a file that uses a new optional member even when the version matches (R4, R6).
  Operators need to upgrade the service before using the member. This catches misspellings too (G2).

## Open points

- **O1.** Which directory should the service team choose for `webhooks.json` (R1)? The options are the process's
  working directory and a directory that the operator configures.
- **O2.** Should the service team require `webhooks.json` on the first upgrade or allow a fallback to environment
  variables when the file is absent (R1)? The draft assumes the file is required.
````

### File: internal/config/webhooks-v1.schema.json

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

I updated ADR-0005 R2, removed the conflicting 31-minute cap from ADR-0006 R2, and revised the timing assumptions in ADR-0007. The half-hour estimate in ADR-0002 is historical context. Its outbox rules still apply.

ADR-0008 is proposed. Where should the service look for `webhooks.json`? Should an upgrade require the file immediately or fall back to environment variables when it’s missing?

The endpoint check needs a separate delivery decision. I propose a record requiring `GET <url>/ping` before the service uses an endpoint, with `{"status":"ok","uptime":<seconds>}` as the required response. Should the service queue events until the endpoint passes the check or skip those events? Skipping them would require a replacement for ADR-0001 R1. The team should also settle how often to retry the check and whether a failed check blocks startup.

## Request 2

### File: docs/adr/0008-sign-webhook-timestamps-and-bodies-with-hmac-sha256.md

````markdown
# Sign webhook timestamps and request bodies with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md).
  ADR-0008 R2 replaces ADR-0003 R2. ADR-0008 R1 adds the timestamp header.
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)

## Context

A shop's auditor no longer accepts SHA-1. In November 2026, someone replayed a recorded `parcel.delivered` webhook
to a shop eight days after the original request. The signature still matched because the sender had signed only
the body.

[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines how to compute an HMAC.

### Goals

- **G1**. Meet the shop's audit requirement.
- **G2**. Let a shop reject a recorded webhook sent again eight days later.
- **G3**. Limit the changes each shop needs to make to its signature checks.

## Decision

We will sign each webhook's timestamp and request body with HMAC-SHA256.

### Rules

#### Timestamp and signature

- **R1** (`signing`). Every webhook attempt carries `X-Parcel-Timestamp` with the time of that attempt in whole
  seconds since January 1, 1970, at 00:00:00 UTC, written in decimal.
- **R2** (`signing`). For every webhook, the service computes HMAC-SHA256 with the signing key of the receiving
  shop. In order, the input bytes are the ASCII value of `X-Parcel-Timestamp`, one ASCII dot (`0x2e`), and the
  exact request body bytes. The service writes the full digest in lowercase hexadecimal to `X-Parcel-Signature`.

### Implementation notes

Adds no requirement. A shop can compute the HMAC over the header value and the raw body before parsing the JSON
(R2). After checking the signature, the shop can compare the signed timestamp with its clock (R1, R2).

### Justification

HMAC-SHA256 meets the auditor's requirement to move away from SHA-1 (R2, G1). Signing the timestamp prevents
someone replaying a recorded request from replacing the timestamp with a recent one while keeping the signature
valid (R1, R2). A shop can then reject the eight-day-old request by checking its age (G2).

### Alternatives considered

- **A1. Sign the timestamp, dot, and request body with HMAC-SHA1.** Shops could keep their existing hash algorithm
  (G3) and check the age of a signed request (G2). The auditor would still reject SHA-1 (R2, G1).

## Consequences

Negative:

- Every shop must change its signature checks. A shop that still checks only the body with HMAC-SHA1 will reject
  webhooks signed under R2. The change meets the audit requirement and lets the shop check the age of a request
  (G1, G2).

Follow-ups:

- `@shop-support` will tell shops how to update their signature checks.
- The platform team will review the chart's generated key length under ADR-0004 R3 and the treatment of existing
  keys on upgrade under ADR-0004 R2.
- On acceptance, add a link to this record under **Related ADRs** in ADR-0003. Name ADR-0008 R2 as the replacement
  for ADR-0003 R2 and ADR-0008 R1 as the addition of the timestamp header.

## Open points

- **O1.** Should the service team timestamp each attempt separately or reuse the first attempt's timestamp on
  retries (R1, R2)? The draft assumes a fresh timestamp for each attempt.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2. ADR-0003 remains accepted and governs signing until the replacement is accepted.

Should retries get a fresh timestamp or reuse the first attempt’s timestamp? The draft uses a fresh timestamp. To reject the eight-day replay, shops also need to check the age of the signed request. What maximum age and clock skew should `@shop-support` tell shops to allow?

The chart’s key length needs a separate decision from the platform team. HMAC-SHA256 accepts 20-byte keys, so the hash alone doesn’t establish a new minimum. What key length does the platform require, and should existing keys stay in use or be rotated on upgrade? A change to the default would replace ADR-0004 R3. Rotation on upgrade would also require replacing ADR-0004 R2. The per-shop key requirement in ADR-0003 R3 applies across upgrades.
