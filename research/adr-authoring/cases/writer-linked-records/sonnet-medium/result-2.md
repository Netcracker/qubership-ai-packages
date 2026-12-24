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
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every 30
  minutes. When it has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before.** This record proposed that schedule earlier. It
  gives up on a delivery after about half an hour, so a shop that is down for a night loses its events (R2).

## Consequences

Negative:

- An endpoint that stays down gets 49 attempts for each event, and the event stays in the outbox for 24 hours (R2). In
  return, a shop that is down for a night still gets its events.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer can stay open for as long as the retries of
ADR-0005 R2 run.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until it succeeds or is marked as failed
  under ADR-0005 R2.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoint registered. The service gives up on an event when the retries of ADR-0005 R2
end, and does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

Each failed event has been tried for as long as ADR-0005 R2 sets. An endpoint that fails three events in a row has
therefore been away for at least that long (R1).

## Open points

- **O1.** Is 3 still the right count in R1? The count was chosen when one event was tried for about half an hour, so that
  a restart of a shop's server would not switch the endpoint off. The answers are to keep 3 or to choose another count.
  The team decides. Until then, R1 assumes 3.
````

### File: docs/adr/0008-read-endpoints-from-a-file.md

````markdown
# Read the endpoints from a versioned file and ping each one before use

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)

## Context

The endpoints are in environment variables, which nobody can read any more with 40 shops. An operator maintains the
endpoints by hand. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read the endpoints from `webhooks.json`, a versioned file that the operator edits, and use an endpoint only once
it answers a ping.

### Terms

- **schema**: [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json), the JSON Schema of
  `webhooks.json`.
- **stops the start**: the process exits with an error before it serves a request or sends a webhook.
- **use an endpoint**: send it the webhook of an event.

### Rules

#### The file

- **R1** (`config`). The service reads its endpoints at start from `webhooks.json`, and from no environment variable.
- **R2** (`config`). A member of `webhooks.json` that the schema does not define stops the start, and the error names the
  member.
- **R3** (`config`). The service reads only the version that the schema fixes for `version`. Any other version stops the
  start.
- **R4** (`config`). A `webhooks.json` that is missing, or that breaks the schema in a way that R2 and R3 do not cover,
  stops the start.

#### Changes to the format

- **R5** (`config`). A change to the schema that adds an optional member keeps the version. A change that removes a
  member, or gives a member another meaning, raises the version.

#### Ping

- **R6** (`delivery`). Before the service uses an endpoint from `webhooks.json`, it sends `GET <url>/ping`. The service
  uses the endpoint only once the endpoint answers `{"status":"ok","uptime":<seconds>}`.

### Implementation notes

Adds no requirement. Embed the schema in the binary and validate the file against it, so that the code and the schema
cannot differ. The `default` of `enabled` is an annotation in JSON Schema, so the code that reads the file has to apply
it. A validator may also treat `format` as an annotation.

### Justification

Rejecting an unknown member reports a misspelled member at start, where ignoring it would leave the endpoint running
with the default (R2).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Nobody can read them with 40 shops. This record reverses that
  earlier answer (R1).

## Consequences

Negative:

- An installation that upgrades without a `webhooks.json` stops the start (R4).
- A shop whose endpoint does not answer the ping gets no webhooks, so every shop needs a `/ping` route (R6).
- A file that uses a newly added member stops the start of an older service, although the version is the same (R2, R5).
  A rollback then needs an edit of the file.

## Open points

- **O1.** Does a missing file, or a file that breaks the schema in another way than R2 and R3 describe, stop the start?
  R4 assumes that it does. The other answer is that the service starts and skips what it cannot read. The team decides.
- **O2.** What happens to the events of an endpoint that has not answered the ping, and when does the service ping it
  again? The events can be kept and sent later, marked as failed, or dropped. Dropping them conflicts with ADR-0001 R1.
  The team decides. This affects R6.
- **O3.** Does an endpoint with `"enabled": false` get no webhooks? If so, this record needs a rule for it, and the team
  has to settle whether such an endpoint still counts as registered under ADR-0001 R1. The team decides.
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

I put both decisions into the records:

- **Retries:** I rewrote ADR-0005 R2 in place, because that record is still `Proposed`. I also updated ADR-0006 and ADR-0007, which relied on the old half-hour schedule.
- **Endpoint file:** ADR-0008 is new, and the format is in `internal/config/webhooks.schema.json`. The version number 1 is in the schema, so ADR-0008 R3 does not repeat it.

All of these records are `Proposed`, so none of them binds code yet.

**Please check these:**

1. **Shops need `/ping`.** Under ADR-0008 R6, a shop without that route gets no webhooks. Have all 40 shops been told?
2. **Switching off (ADR-0007 O1):** one failed event now means a full day without success. Should the count in ADR-0007 R1 stay at 3?
3. **File errors (ADR-0008 O1):** should a missing or otherwise invalid file stop the start? I assumed so. This also decides what an existing installation gets on upgrade.
4. **Unanswered ping (ADR-0008 O2):** what happens to that endpoint's events, and when is it pinged again?
5. **`enabled: false` (ADR-0008 O3):** does it mean that the endpoint gets no webhooks?
6. **Versioning:** does a new *required* member, or a new event name in `events`, raise the version? ADR-0008 R5 covers neither.

**Two records or one:** the ping is a separate decision from the file format, and it affects the shops. I suggest moving ADR-0008 R6 and ADR-0008 O2 into their own record. Shall I?

**Left unchanged:** the Context of ADR-0002 still says that a failed webhook is retried for about half an hour. The record is `Accepted`, and none of its rules depends on that figure, so I did not edit it.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha256.md

````markdown
# Sign each webhook with HMAC-SHA256 over its timestamp and body

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.
  ADR-0008 R2 adds a requirement to it.
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November 2026, somebody sent a recorded `parcel.delivered` webhook to a
shop a second time, eight days later. The signature was still valid, because it covered the request body alone.

## Decision

We will sign each webhook with HMAC-SHA256 over a timestamp and the request body.

### Rules

#### Signature

- **R1** (`signing`). The signature in `X-Parcel-Signature` is the [HMAC](https://www.rfc-editor.org/rfc/rfc2104)-SHA256
  of the value of `X-Parcel-Timestamp`, a dot, and the request body, in lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time of the delivery attempt, in
  seconds since 1970.

### Implementation notes

Adds no requirement. Read the clock once for each attempt, and use that value both in the header and in the signed
bytes. Sign the body bytes exactly as they are sent.

### Alternatives considered

- **A1. Add the timestamp and keep SHA-1.** Shops would have less to change. It addresses the replayed webhook, but the
  auditor still would not accept the signature (R1).

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A check that still computes HMAC-SHA1 over the body fails
  on every webhook (R1).
- The timestamp alone does not stop a replay. A shop refuses a replayed webhook only if its code also rejects an old
  timestamp.

Follow-ups:

- @shop-support tells every shop to change its signature check and to reject a webhook with an old timestamp.
- The platform team settles the key length of ADR-0004 R3, which does not fit SHA-256.
- When this record is accepted, ADR-0003 gains this line under **Related ADRs**: ADR-0008 R1 replaces ADR-0003 R2, and
  ADR-0008 R2 adds a requirement to ADR-0003.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` carry? R2 assumes the time of each delivery attempt. The other answer is
  the time of the event, and then a shop that rejects old timestamps would also reject late retries. The team decides.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. It replaces ADR-0003 R2 and adds the timestamp header. ADR-0003 stays unchanged until ADR-0008 is accepted.

**Before acceptance:**

1. **Timestamp (ADR-0008 O1):** your notes don't say which time the header carries. I assumed the time of each delivery attempt. Is that right?
2. **Age limit:** how old a timestamp should @shop-support tell shops to accept? Without an age check on the shop's side, the November replay would still work.
3. **Switchover:** as written, the new signature applies to every webhook from the upgrade on. Shops that haven't changed their code will fail the check at once. Do you want a transition period? That would need another rule.

**Not added as a rule:** "a shop cannot fake a webhook to another shop, also after a chart upgrade". ADR-0003 R3 and ADR-0004 R2 already cover this.

**For the platform team:** RFC 2104 strongly discourages HMAC keys shorter than the hash output, which is 32 bytes for SHA-256. Changing the generated length means replacing ADR-0004 R3 in a new record. They also need to decide what happens to existing keys, which ADR-0004 R2 keeps on upgrade.
