## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment.

Last week, a shop's server was down overnight. The shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If the first attempt gets no 2xx response, the service retries the delivery 5 minutes after
  that attempt and every 30 minutes thereafter until it gets a 2xx response. If the delivery has yet to succeed
  24 hours after the first attempt, the service marks it as failed and stops retrying.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

The longer retry period gives a shop time to recover from an overnight outage and still receive its events (R2).

## Consequences

Negative:

- A shop that stays offline can wait up to 24 hours for a final failure status (R2). The extra time gives the shop
  more chances to receive the event.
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

## Context

Some shops close and leave their endpoint registered. The service retries each new event for such a shop until it
marks the delivery as failed.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can result from a temporary outage. Requiring 3 consecutive failures gives the shop more
chances to recover before the service switches off its endpoint (R1).
````

### File: docs/adr/0008-read-endpoints-from-webhooks-json.md

````markdown
# Read webhook endpoints from `webhooks.json` at startup

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md). ADR-0008 R6 replaces ADR-0001 R1.

## Context

Operators configure webhook endpoints through environment variables. With 40 shops, they struggle to read the
configuration. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read endpoint registrations from a versioned JSON file at startup and use those registrations to select
which events to send to each endpoint.

### Terms

- **Stops startup** means the service exits before it serves requests or sends webhooks. The configuration loader
  meets this requirement by returning an error to the service.

### Rules

#### Loading the file

- **R1** (`config`). At startup, the service reads endpoint registrations only from `webhooks.json`. If the file
  is missing or unreadable, the service stops startup. This applies on upgrade to installations that configured
  endpoints through environment variables.
- **R2** (`config`). The service reads version 1 of `webhooks.json`. If `version` is missing, is not a whole
  number, or has any value other than 1, the service stops startup.
- **R3** (`config`). The service validates version 1 of `webhooks.json` against
  [the webhook configuration schema](../../internal/config/webhooks.schema.json). If the file contains invalid JSON
  or fails validation, the service stops startup.
- **R4** (`config`). If an object in `webhooks.json` contains a member the schema does not define for that object,
  the service stops startup and reports the name of the unknown member.

#### Versioning the format

- **R5** (`config`). Adding an optional member keeps the format version unchanged. Removing a member or changing
  its meaning requires a new version.

#### Selecting endpoints

- **R6** (`config`, `delivery`). The service sends each parcel event to every enabled endpoint registered for that
  parcel whose `events` list includes the event type. An endpoint with no `enabled` member is enabled.

### Justification

A single file lets an operator review all registrations together (R1). Reporting an unknown member by name lets
the operator find a typo before the service sends any webhooks (R4).

### Alternatives considered

- **A1. Keep endpoint registrations in environment variables.** R1 reverses this choice. With 40 shops, operators
  have trouble finding the settings for a single endpoint.

## Consequences

Negative:

- Operators must move existing registrations to `webhooks.json` before upgrading. An installation with only
  environment variables stops startup (R1).
- An older service can stop startup when an operator adds an optional member at the same version (R4, R5).
  Strict validation catches typos before they affect deliveries.

Follow-ups:

- On acceptance, add a backlink under **Related ADRs** in ADR-0001 stating that ADR-0008 R6 replaces ADR-0001 R1.

## Open points

- **O1.** Should the service stop startup when `webhooks.json` is missing, or should it start with no endpoint
  registrations? The service team decides. R1 assumes startup stops.
- **O2.** Does `events` limit delivery to the listed event types, or does every registration receive every parcel
  event? The service team decides. R6 assumes the list limits delivery.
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

I updated ADR-0005 R2 and ADR-0006 R2, and revised the context and justification in ADR-0007. Deliveries can overlap, so three consecutive failures alone establish no minimum outage duration. I also added ADR-0008 and the JSON Schema.

Two questions block acceptance of ADR-0008. Should a missing file stop startup or leave the service with no registrations? Should `events` limit delivery to the listed types or should every registration receive every event? The draft assumes startup stops and the list limits delivery. That filter requires replacing ADR-0001 R1 on acceptance.

Would you like a separate ADR for the endpoint check? It would require `GET <url>/ping` before the service uses an endpoint and a response of `{"status":"ok","uptime":<seconds>}`. Should a failed check stop startup, or should the service keep that endpoint inactive and retry the check?

## Request 2

### File: docs/adr/0008-sign-webhook-timestamps-and-bodies-with-hmac-sha256.md

````markdown
# Sign webhook timestamps and bodies with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md). ADR-0008 R2 replaces ADR-0003 R2.
  ADR-0008 R1 adds a timestamp header to ADR-0003.

## Context

A shop's auditor no longer accepts SHA-1.

In November, someone sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
original delivery. The signature still verified because it covered only the request body.

### Goals

- **G1**. Meet the auditor's requirement to move away from SHA-1.
- **G2**. Let a shop reject a recorded webhook that arrives days after the service sent it.
- **G3**. Limit the changes shops need to make to their signature checks.

## Decision

We will include a timestamp in each webhook and sign the timestamp and request body with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the time of signing as a decimal integer
  counting whole seconds since January 1, 1970, at 00:00:00 UTC.
- **R2** (`signing`). The service computes HMAC-SHA256 over the bytes of `X-Parcel-Timestamp`'s value, followed
  by one ASCII dot (`.`), followed by the exact request body bytes. The service encodes the result in lowercase
  hexadecimal.

### Implementation notes

Adds no requirement. For the HMAC calculation in R2, see [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104).

### Justification

Signing the timestamp lets a shop check the age of a webhook and detect a change to the timestamp using the same
signature (R1, R2). To reject the eight-day replay, the shop must check the age as well as verify the signature
(G2).

### Alternatives considered

- **A1. Sign the timestamp and body with HMAC-SHA1.** Shops could keep their existing hash algorithm (G3) and
  reject stale webhooks if they checked the timestamp (G2). The auditor would still reject SHA-1 (G1), so R2
  requires HMAC-SHA256.
- **A2. Keep the signature over the body alone.** R2 reverses the choice in ADR-0003 R2. A sender could change
  an unsigned timestamp on a recorded webhook without invalidating the signature (G2).

## Consequences

Negative:

- Every shop must change its signature check. A verifier that uses the old algorithm and signs only the body
  will reject webhooks signed under R2. The change meets the auditor's requirement and lets shops verify the
  timestamp (G1, G2).

Follow-ups:

- `@shop-support` will tell every shop how to update its signature check and use the signed timestamp to reject
  stale webhooks.
- The platform team will propose a replacement for the generated key length in ADR-0004 R3 and address existing
  keys on upgrade under ADR-0004 R2.
- On acceptance, add a backlink under **Related ADRs** in ADR-0003 stating that ADR-0008 R2 replaces ADR-0003 R2
  and ADR-0008 R1 adds a timestamp header.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2. ADR-0003 remains accepted, and its current signature rule governs until ADR-0008 is accepted.

The signed timestamp lets shops detect an eight-day replay if they check the webhook’s age. Should each shop choose its own age limit, or should the service publish a common limit and allowance for clock skew?

I treated isolation between shops after chart upgrades as a requirement already covered by ADR-0003 R3 and ADR-0004 R2. The platform team’s key-length change needs a separate decision. Should it apply only to newly generated keys, or should the team also propose replacing existing keys on upgrade?
