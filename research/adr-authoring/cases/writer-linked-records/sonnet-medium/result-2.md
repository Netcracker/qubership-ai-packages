## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down, for a moment or for hours. In
December 2026, a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes until it succeeds. When it has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

## Consequences

Negative:

- An endpoint that is down only for a moment gets the event again after 5 minutes at the earliest (R2).
- The outbox holds the events of an endpoint that is down for up to 24 hours (R2).
- An event is still marked as failed when its endpoint stays down for 24 hours (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer can stay open until the retries of ADR-0005 R2
have ended.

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

Some shops close and leave their endpoint registered. The service gives up on an event only when the retries of
ADR-0005 R2 end, and it goes through those retries again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An endpoint that fails three events in a row has been away at least as long as the service retries one event (R1).
````

### File: docs/adr/0008-register-endpoints-in-webhooks-json.md

````markdown
# Register the endpoints in a versioned file, `webhooks.json`

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R7 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are set in environment variables, which nobody can read any more with 40 shops. The operator edits the
configuration by hand. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read the endpoints at start from a versioned file, `webhooks.json`, and send events to an endpoint from the file
once it has answered a ping.

### Terms

- **webhook config file**: the file `webhooks.json` that holds the endpoints.
- **schema**: [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json), the JSON Schema of
  the webhook config file.
- **stops the start**: the process exits before it serves a request. A parser meets this by returning an error.

### Rules

#### File

- **R1** (`config`). The service reads the endpoints at start from the webhook config file, and from no environment
  variable.
- **R2** (`config`). A webhook config file whose `version` is not the one that the schema states stops the start.
- **R3** (`config`). A member of the webhook config file that the schema does not define stops the start, and the error
  names the member.
- **R4** (`config`). A webhook config file that is missing, is not JSON, or breaks a constraint of the schema that R2 and
  R3 do not cover stops the start.
- **R5** (`config`). A change to the schema that removes a member or gives a member another meaning raises `version`. A
  change that adds an optional member keeps `version`.

#### Endpoints

- **R6** (`delivery`). Before the service uses an endpoint from the webhook config file, it sends `GET <url>/ping`. The
  service sends no event to the endpoint until the endpoint has answered `{"status":"ok","uptime":<seconds>}`.
- **R7** (`delivery`). The service sends each event of a parcel to every endpoint whose entry has the parcel's shop in
  `shop` and the type of the event in `events`, with these exceptions:
  - an endpoint whose `enabled` is `false` gets no event;
  - an endpoint that has not answered the ping of R6 gets no event;
  - an endpoint that is switched off under ADR-0007 R1 gets no event, an exception that holds only while ADR-0007 R1
    binds the change.

### Implementation notes

Adds no requirement. Embed the schema in the binary and validate the file against it before decoding. JSON Schema
2020-12 treats `format` as an annotation by default, so turn on format assertion in the validator for `url`.

## Consequences

Negative:

- A shop gets no events until its endpoint answers the ping, so every existing shop has to add it (R6, R7).
- An existing installation has to write the webhook config file before the upgrade, because the environment variables
  are no longer read (R1, R4).
- One wrong entry stops the start, and with it the deliveries to every shop (R3, R4).
- A change to the file takes effect at the next start (R1).
- An older release of the service stops at a file that uses a newer optional member, although `version` is the same
  (R3, R5).

Follow-ups:

- Tell the shops to serve `GET <url>/ping` before the upgrade.
- When this record is accepted, add to ADR-0001 under **Related ADRs** that ADR-0008 R7 replaces ADR-0001 R1.

## Open points

- **O1.** R4 assumes that a missing file, a file that is not JSON, and any other schema violation stop the start. The
  other answer is to skip a wrong entry and start with the rest. The team decides. Affects R4.
- **O2.** What happens to an event for an endpoint that has not answered the ping yet: is it kept in the outbox and sent
  later, or dropped? The team decides. Affects R6 and R7.
- **O3.** When does the service ping again after a wrong answer or none: at intervals, at the next event, or only at the
  next start? Does the answer also need a 2xx status? The team decides. Affects R6.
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

Both items are in the records.

**Retries.** ADR-0005 was still `Proposed`, so I changed ADR-0005 R2 in place. I also updated what depended on the old 31 minutes:

- ADR-0006 R2 and the Context of ADR-0006.
- The Context and Justification of ADR-0007. I removed the reason about a server restart, because a restart no longer makes an event fail.

The Context of ADR-0002 still says "about half an hour". ADR-0002 is accepted, so I left it as it is.

**Endpoint file.** This is the new ADR-0008, with your schema in `internal/config/webhooks.schema.json`.

- **ADR-0001 R1:** it says every registered endpoint gets each event. Disabled or unpinged endpoints break that, so ADR-0008 R7 replaces ADR-0001 R1 once ADR-0008 is accepted.
- **Version number:** ADR-0008 R2 takes the number from the schema, which says 1. A later version then needs no new record just to change the number.

Questions for you:

1. ADR-0008 has three open points (invalid files, events that arrive before a successful ping, and ping retries). They block acceptance. What should the answers be?
2. Should ADR-0007 R1 still wait for 3 failed events? One failed event now already means 24 hours without success.
3. Does adding a new *required* member raise `version`? Your notes cover only optional, removed, and redefined members.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-hmac-sha256.md

````markdown
# Sign the timestamp and body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.
  ADR-0008 R2 adds a requirement.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1.

In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days later. The
signature was still valid, because it covered the body alone.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). The signature is the HMAC-SHA256 ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)) of the value
  of `X-Parcel-Timestamp`, a `.`, and the request body, in lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which the service sends it,
  in seconds since 1970.

### Justification

SHA-256 meets the auditor's demand (R1). The signature covers the timestamp, so a sender without the key cannot give a
recorded webhook a newer time (R1).

### Alternatives considered

- **A1. Sign the body alone with HMAC-SHA1.** This record reverses that earlier answer: the auditor does not accept it,
  and a recorded webhook stays valid.
- **A2. Add the timestamp and stay with HMAC-SHA1.** Shops would have less to change. It addresses the repeated webhook
  but not the auditor's demand. Rejected by R1.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A check that still expects the old signature fails for
  every webhook (R1).
- The timestamp stops a repeated webhook only where the shop rejects an old `X-Parcel-Timestamp`. The service cannot
  enforce that check.

Follow-ups:

- @shop-support: tell every shop how to check the new signature and to reject an old `X-Parcel-Timestamp`.
- Platform team: choose a signing key length that fits HMAC-SHA256. ADR-0004 is accepted, so a change to its rules takes
  a new record.
- When this record is accepted, add to ADR-0003 under **Related ADRs** that ADR-0008 R1 replaces ADR-0003 R2 and that
  ADR-0008 R2 adds a requirement.

## Open points

- **O1.** R2 assumes that the timestamp is the time of each send, so a retry gets a new timestamp and signature. The other
  answer is the time of the event, which makes a late retry look old to the shop. The team decides. Affects R1 and R2.
- **O2.** R1 assumes that all shops switch at once. The other answer is a transition period in which each webhook also
  carries the HMAC-SHA1 signature in a second header, which needs a further rule and may not satisfy the auditor. The
  team decides, with @shop-support. Affects R1.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R1 replaces ADR-0003 R2 once ADR-0008 is accepted.

**The timestamp alone does not stop the November replay.** Each shop also has to reject old timestamps. I put that in the follow-up for @shop-support.

Questions for you:

1. Is the timestamp the time of each send? (ADR-0008 O1)
2. Do all shops switch at once, or is there a transition period? Without one, a shop that has not updated its check will reject every webhook. (ADR-0008 O2)
3. What maximum age should @shop-support tell shops to accept? Your notes give none.

For the platform team:

- **Key length:** ADR-0004 R3 generates 20-byte keys by default, while RFC 2104 recommends at least 32 bytes for SHA-256.
- **Existing keys:** ADR-0004 R2 keeps them on upgrade, so a new default length alone does not lengthen them.

I added no rule for "a shop cannot fake a webhook to another shop". ADR-0003 R3 already gives each shop its own key, and ADR-0004 R2 keeps the keys across chart upgrades. Whatever the platform team changes should preserve both.
