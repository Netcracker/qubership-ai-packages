## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment or for hours. In
December 2026 a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt, and then every
  30 minutes. When the delivery has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

## Consequences

Negative:

- An event whose first attempt fails arrives at least 5 minutes late (R2).
- An endpoint that stays down gets 49 attempts for each event (R2).
- The outbox table keeps an undelivered event for up to 24 hours, so a long outage makes the table grow (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer for a failing delivery is final only when the
retries of ADR-0005 R2 have ended.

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

Some shops close and leave their endpoint registered. The service retries every new event of such a shop until the
delivery is marked as failed (ADR-0005 R2).

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An event is marked as failed only after the retries of ADR-0005 R2 have run out. An endpoint with three failed events in
a row has therefore been away much longer than a restart of the shop's server takes (R1).

## Open points

- **O1.** Is 3 still the right number of failed events? A single failed event now means a long outage. The answers under
  consideration are to keep 3 or to switch off after 1. The team decides. Affects R1.
````

### File: docs/adr/0008-register-endpoints-in-webhooks-json.md

````markdown
# Register the endpoints in webhooks.json

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R6 replaces ADR-0001 R1.
- [ADR-0002: Keep each event in an outbox table until it is delivered](0002-keep-events-in-an-outbox.md)
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are held in environment variables, which nobody can read any more with 40 shops. An operator maintains the
list of endpoints by hand.

## Decision

We will register the endpoints in `webhooks.json`, a versioned file that the operator edits and the service reads at
start. The service will use an endpoint of the file once the endpoint has answered a ping.

### Terms

- **the schema**: the JSON Schema in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json).
- **stops the start**: the process exits before it serves a request. A parser meets this by returning an error.

### Rules

#### File

- **R1** (`config`). The service reads the endpoints at start from `webhooks.json` and from no other source.
- **R2** (`config`). A member of `webhooks.json` that the schema does not define stops the start, and the error names the
  member.
- **R3** (`config`). The service reads version 1 of `webhooks.json`. Any other `version` stops the start.
- **R4** (`config`). A `webhooks.json` that is missing or is not JSON stops the start, and the error names the file. A
  value that the schema rejects, or a required member that is absent, stops the start, and the error names the member.
- **R5** (`config`). A change to the schema that adds an optional member keeps the `version`. A change that removes a
  member or gives a member another meaning raises the `version`.

#### Use of an endpoint

- **R6** (`delivery`). The service sends each event of a parcel to every endpoint in `webhooks.json` whose `shop` is the
  shop of the parcel, whose `events` lists the type of the event, and whose `enabled` is `true` or absent, with two
  exceptions. R7 limits when an endpoint is used. An endpoint that is switched off under ADR-0007 R1 gets no event; this
  second exception holds only while ADR-0007 R1 binds the change.
- **R7** (`delivery`). Before the service uses an endpoint from `webhooks.json`, it sends `GET <url>/ping`. The service
  uses the endpoint once the endpoint answers `{"status":"ok","uptime":<seconds>}`.

### Implementation notes

Adds no requirement. Validate the file against the schema before you decode it. `DisallowUnknownFields` of
`encoding/json` is not enough for R2, because `encoding/json` matches member names case-insensitively and so accepts
`Enabled` for `enabled`.

An example of the file:

```json
{
  "version": 1,
  "endpoints": [
    {
      "shop": "example-shop",
      "url": "https://shop.example.com/hooks",
      "events": ["parcel.delivered", "parcel.returned"],
      "enabled": false,
      "note": "Paused while the shop moves servers"
    }
  ]
}
```

### Justification

An unknown member stops the start (R2) because a typo in `enabled` once kept an endpoint running for a week.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This is the earlier answer that this record reverses. Nobody can
  read the variables with 40 shops. Rejected by R1.

## Consequences

Negative:

- An existing installation needs a `webhooks.json` before the upgrade, because the service no longer reads the endpoints
  from environment variables (R1, R4).
- Every shop's server has to answer the ping, or the service does not use its endpoint (R7).
- An edit of the file takes effect only at the next start (R1).
- An older release stops at a file that uses a newer optional member, although the `version` is the same (R2, R5).

Follow-ups:

- When this record is accepted, ADR-0001 gets a line under **Related ADRs**: ADR-0008 R6 replaces ADR-0001 R1.

## Open points

- **O1.** What happens to an event while its endpoint has not answered the ping, and when does the service ping again?
  The event could wait in the outbox or be marked as failed. The team decides. Affects R6 and R7.
- **O2.** R1 assumes that the service stops reading the environment variables at once. The other answer is to read them
  for one more release. The team decides. Affects R1 and R4.
- **O3.** R4 assumes that a missing file or any violation of the schema stops the start. The other answer is to skip the
  faulty endpoint and start. The team decides. Affects R4.
- **O4.** Does a new required member raise the `version`? The assumed answer is yes, but R5 does not cover the case yet.
  The team decides. Affects R5.
- **O5.** What happens to an undelivered event in the outbox (ADR-0002) when its endpoint is removed or disabled before a
  restart? The event could be dropped or marked as failed. The team decides. Affects R6.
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

Both items are on the branch.

**Retries.** I changed ADR-0005 R2 in place, since ADR-0005 is still `Proposed`. I also edited two other `Proposed` records that relied on the old half-hour window:

- **ADR-0006:** removed the 31 minutes from the Context and from ADR-0006 R2.
- **ADR-0007:** updated the Context and Justification, and added an open point. A single failed event now means a long outage, so should ADR-0007 R1 still wait for 3?

ADR-0002 is `Accepted`, and its Context still says a webhook is retried for about half an hour. I left it unchanged. Its rules still work with the new schedule.

**Endpoint file.** The new record is ADR-0008, and your schema is now in `internal/config/webhooks.schema.json`. ADR-0008 R6 replaces ADR-0001 R1, because disabled endpoints and endpoints that haven't answered the ping get no events.

Please answer these before ADR-0008 is accepted:

1. What happens to events while an endpoint hasn't answered the ping, and when is it pinged again?
2. Should the service still read the environment variables for one release?
3. Should a missing or invalid file stop the start, as I assumed, or only skip the faulty endpoint?
4. Does a new required member raise the `version`?
5. What happens to pending events of an endpoint that is removed or disabled?

Also check these:

- **Ping:** it is a new obligation on every shop, so it could be a record of its own. Do you want it split out?
- **URL validation:** many validators treat `"format": "uri"` as a note and don't enforce it, so `https://` alone can pass the schema.
- **Signing keys:** ADR-0004 R1 has the chart generate a key when a shop is added. Check that adding a shop to `webhooks.json` also adds it to the chart.

## Request 2

### File: docs/adr/0008-sign-webhooks-with-hmac-sha256.md

````markdown
# Sign each webhook with HMAC-SHA256 over its timestamp and body

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.
  ADR-0008 R2 is added.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November 2026 somebody sent a recorded `parcel.delivered` webhook to a shop
a second time, eight days later. The signature was still valid, because it covered the body alone.

[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines how an HMAC is computed.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). The signature in `X-Parcel-Signature` is the HMAC-SHA256, in lowercase hexadecimal, of the value of
  `X-Parcel-Timestamp`, a dot, and the request body.
- **R2** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which that attempt is sent, in
  seconds since 1970.

### Implementation notes

Adds no requirement. The signed input is `<timestamp>.<body>`. Use the same bytes for the body as the request sends.

### Justification

The signature covers the timestamp (R1), so nobody can give a recorded webhook a newer timestamp without the signing
key. A shop can then reject a webhook that is too old.

### Alternatives considered

- **A1. Add the timestamp and keep HMAC-SHA1.** Shops would have less to change. It addresses the repeated webhook but
  not the auditor's objection to SHA-1. Rejected by R1.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A check written for HMAC-SHA1 over the body rejects every
  webhook signed as R1 says.
- A repeated webhook still has a valid signature. A shop stops it only if the shop also rejects an old timestamp.
- Until the length of generated keys changes, the chart's default key of 20 bytes (ADR-0004 R3) is shorter than the 32
  bytes that [section 3 of RFC 2104](https://www.rfc-editor.org/rfc/rfc2104#section-3) advises as a minimum for SHA-256.

Follow-ups:

- @shop-support tells every shop to verify the new signature and to reject an old timestamp.
- The platform team decides the length of signing keys for HMAC-SHA256, which affects ADR-0004 R3.
- When this record is accepted, ADR-0003 gets a line under **Related ADRs**: ADR-0008 R1 replaces ADR-0003 R2, and
  ADR-0008 R2 is added.

## Open points

- **O1.** How do shops move to the new signature? R1 assumes a switch at once. The other answer is to send the old and
  the new signature side by side for a period. The team decides, with @shop-support. Affects R1.
- **O2.** R2 assumes that each attempt, including a retry, gets a new timestamp. The other answer is to keep the
  timestamp of the first attempt. The team decides. Affects R2.
- **O3.** How old can a timestamp be before a shop should reject the webhook? @shop-support needs the number to tell the
  shops. The team decides. Affects no rule of this service.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R1 replaces ADR-0003 R2, and ADR-0003 itself stays unchanged until ADR-0008 is accepted.

Please answer these before acceptance:

1. **Rollout:** can every shop switch at once? As written, a shop that hasn't updated its check rejects every webhook. The alternative is to send both signatures for a while.
2. **Retries:** is a new timestamp for each attempt right? I assumed so, because a shop that rejects old timestamps could otherwise reject late retries.
3. **Maximum age:** how old a timestamp should shops reject? The timestamp alone doesn't stop a repeat. @shop-support has to tell shops to check its age, and a repeat within the allowed age still passes.

About your notes:

- **One shop faking another's webhook:** I added no rule, because ADR-0003 R3 (a key per shop) and ADR-0004 R2 (upgrades keep keys) already cover it.
- **Key length:** I set no new length and left it to the platform team. A change to ADR-0004 R3 needs a record of its own. Because of ADR-0004 R2, existing keys also stay as they are through an upgrade, so the team needs to decide whether and how to replace them.
