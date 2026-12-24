## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. Last week, a shop's
server was down all night. The shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Terms

- **Attempt**. One request to deliver an event to an endpoint. The time of an attempt is the time the service starts
  the request.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If the first attempt gets no 2xx response, the service retries the delivery 5 minutes after
  the first attempt. After each retry that gets no 2xx response, the service retries 30 minutes after that attempt.
  The service stops retrying on success. If the delivery has yet to succeed 24 hours after the first attempt, the
  service marks it as failed and stops retrying.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

The longer retry period gives a shop time to recover from an overnight outage (R2).

### Alternatives considered

- **A1. Retry after 1, 2, 4, 8, and 16 minutes.** This was the previous schedule. It exhausted the retries in about
  half an hour, well before the shop's server came back online. R2 replaces that schedule.

## Consequences

Negative:

- A shop whose endpoint stays down waits 24 hours for a final failure status (R2). During that time, the service can
  still deliver the event if the endpoint recovers.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. After a failed attempt, the help desk needs to know
whether the service can still deliver the event under ADR-0005 R2.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until it succeeds or the service marks
  it as failed under ADR-0005 R2.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

## Context

Some shops close and leave their endpoint registered. The service retries delivery to such an endpoint for every
new event of the shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can result from a restart of the shop's server. Waiting for three consecutive failures gives
the shop a chance to recover before the service switches off the endpoint (R1).
````

### File: docs/adr/0008-read-webhook-endpoints-from-webhooks-json.md

````markdown
# Read webhook endpoints from `webhooks.json` at startup

## Status

Proposed

## Context

Operators configure webhook endpoints in environment variables. With 40 shops, they struggle to read the settings.
A typo in `enabled` once kept an endpoint running for a week.

### Goals

- **G1**. Let operators review and edit the endpoints of all shops in one place.
- **G2**. Make a mistyped member name easy to find before the service sends any webhooks.

## Decision

We will read webhook endpoints at startup from `webhooks.json`, a file that operators edit by hand.

### Terms

- **Stops startup**. The process exits before it serves a request or sends a webhook. The configuration reader
  returns an error to the caller.
- **Unknown member**. A member of the top-level object or an endpoint object whose name the schema for the file's
  version omits from that object's properties.

### Rules

#### Reading the file

- **R1** (`config`). At startup, the service reads webhook endpoints only from `webhooks.json`. If the file is
  missing or unreadable, the service stops startup.
- **R2** (`config`). The service accepts only the whole number `1` as the value of `version` in `webhooks.json`.
  A missing `version` or any other value stops startup.
- **R3** (`config`). A version 1 file that fails validation against
  [the webhook configuration schema](../../internal/config/webhooks.schema.json) stops startup. Validation includes
  the URI format check.
- **R4** (`config`). An unknown member in `webhooks.json` stops startup. The error names the unknown member.
- **R5** (`config`). The service registers each enabled endpoint in `webhooks.json` for the event types listed in
  its `events` array. The service treats an omitted `enabled` as `true` and skips endpoints with `enabled` set to
  `false`.

#### Changing the format

- **R6** (`config`). Adding an optional member to the webhook configuration schema keeps the file format version
  unchanged.
- **R7** (`config`). Removing a member from the webhook configuration schema or changing a member's meaning
  requires a higher file format version.

### Justification

Naming the unknown member lets the operator find a typo even when the file contains dozens of endpoints (G2, R4).
Keeping the version when an optional member is added lets operators keep their existing files (R6).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This was the previous arrangement. Operators could no longer
  readily review the settings for 40 shops (G1). R1 replaces it.

## Consequences

Negative:

- An operator upgrading an installation that uses environment variables must supply `webhooks.json` before the
  service can start (R1). This gives the operator one place to review the endpoints (G1).
- An older service stops startup if an operator adds a member that only a newer service recognizes, even when both
  read the same file format version (R4, R6). This catches misspelled member names as well (G2).

## Open points

- **O1.** Should an upgrade stop startup when `webhooks.json` is missing, as R1 proposes, or should the service
  read the existing environment variables until the operator supplies the file? The service team decides.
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

I updated ADR-0005 R2, removed the 31-minute limit from ADR-0006 R2, and revised the reasoning in ADR-0007. The three-event threshold in ADR-0007 R1 still applies. Three events can fail concurrently, so their failures alone establish no minimum outage duration beyond the retry period for one event.

I added ADR-0008 and put the supplied schema in `internal/config/webhooks.schema.json`. I took the retry intervals to run from the start of each attempt. Should they instead run from the time each attempt fails?

ADR-0008 remains proposed pending a decision on upgrades. Should a missing `webhooks.json` stop startup or should the service fall back to the environment variables?

I propose a separate ADR for the endpoint check. Should the service register an endpoint only after `GET <url>/ping` returns `{"status":"ok","uptime":<seconds>}`, or should it register the endpoint immediately and hold deliveries until that response arrives? The latter would require a replacement for ADR-0001 R1. When should the service repeat a failed check?

## Request 2

### File: docs/adr/0008-sign-each-webhook-with-its-timestamp-using-hmac-sha256.md

````markdown
# Sign each webhook with its timestamp using HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md). ADR-0008 R2 replaces
  ADR-0003 R2. ADR-0008 R1 adds the timestamp header.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to
a shop eight days after the original delivery. The signature still verified because it covered only the request body.

### Goals

- **G1**. Meet the auditor's requirements.
- **G2**. Let a shop detect a replay of an old webhook even if the sender changes the timestamp.
- **G3**. Limit the changes shops need to make to their signature checks.

## Decision

We will sign each webhook with HMAC-SHA256 and include the timestamp in the signed data.

### Rules

#### Webhook signature

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the time the service sends the request, in
  whole seconds since January 1, 1970, at 00:00:00 UTC. The service writes the value as decimal digits.
- **R2** (`signing`). For every webhook, including those sent after an upgrade, the service computes HMAC-SHA256
  with the receiving shop's signing key. The input is the value of `X-Parcel-Timestamp` as sent, followed by one
  ASCII dot (`.`), followed by the exact bytes of the request body. The service writes the result in lowercase
  hexadecimal in `X-Parcel-Signature`.

### Implementation notes

Adds no requirement. For the HMAC computation in R2, see [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104).

### Justification

Signing the timestamp lets a shop check the age of a webhook and detect any change to the timestamp when it
verifies the signature (G2, R1, R2).

### Alternatives considered

- **A1. Keep the HMAC-SHA1 signature over the request body alone.** This was the previous decision. A shop could
  verify the replayed request eight days later and had no signed timestamp to check. R2 replaces this option.
- **A2. Sign the timestamp and body with HMAC-SHA1.** Shops could keep their existing hash function (G3) and check
  the age of the webhook (G2). The auditor's objection to SHA-1 rules out this option (G1, R2).

## Consequences

Negative:

- Every shop must change its signature check. A shop that still computes HMAC-SHA1 over the body alone will reject
  webhooks from the upgraded service (R2). The change meets the auditor's requirement and lets the shop check the
  signed timestamp (G1, G2).

Follow-ups:

- `@shop-support` will tell every shop how to update its signature check.
- The platform team will address the length of generated keys under ADR-0004 R3 for HMAC-SHA256.
- On acceptance, add a link under **Related ADRs** in ADR-0003 stating that ADR-0008 R2 replaces ADR-0003 R2 and
  ADR-0008 R1 adds the timestamp header.
````

### Message to the user

ADR-0008 is proposed. ADR-0003 R2 governs signing until acceptance. The protections against one shop forging another shop’s webhooks, including after a chart upgrade, already have a home in ADR-0003 R3 and ADR-0004 R2.

I used the time of each request for `X-Parcel-Timestamp`. Should retries carry a fresh timestamp or the timestamp of the first attempt?

A shop must check the timestamp’s age to reject the eight-day replay. The recorded request can still pass signature verification. Should we specify a maximum age and allowed clock skew for shops, or leave those choices to each shop?

The platform team’s key-length change needs a separate decision for ADR-0004 R3. What length should the chart generate, and should the change apply only to new keys or also to existing keys?
