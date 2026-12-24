## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down, for a moment or for hours. In
December 2026 a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every 30
  minutes until it succeeds. A delivery that has not succeeded 24 hours after the first attempt is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before.** This was the earlier answer of this record. It
  gives up after 31 minutes, so a shop whose server is down for a night loses its events. Rejected by R2.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is final only once the delivery has succeeded or
is marked as failed under ADR-0005 R2.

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

Some shops close and leave their endpoint registered. The service tries every new event of such a shop for the whole
retry period of ADR-0005 R2 before it gives up on the event.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An event is marked as failed only after the whole retry period of ADR-0005 R2, so a restart of the shop's server does
not switch its endpoint off (R1).

## Open points

- **O1.** Does R1 keep the count of 3? The count was chosen when a restart of the shop's server could make a single
  event fail. With the retry period of ADR-0005 R2, one failed event already shows a long outage. The answers are to
  keep 3 or to switch off after the first failed event, which would also change the Decision. The approvers of this
  record decide. Affects R1.
````

### File: docs/adr/0008-read-endpoints-from-a-file.md

````markdown
# Read the webhook endpoints from `webhooks.json`

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R6 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints of 40 shops are in environment variables. An operator maintains them by hand. A typo in `enabled` once
kept an endpoint running for a week.

## Decision

We will read the endpoints, and which events each of them receives, from the file `webhooks.json`, which the operator
edits by hand.

### Terms

- **entry**: one item of the `endpoints` array in `webhooks.json`.
- **stops the start**: the service process exits with an error before it sends a webhook. A parser meets this by
  returning an error.

### Rules

#### Source

- **R1** (`config`). The service reads the endpoints once, at start, from `webhooks.json` and from no other source. A
  missing or unreadable `webhooks.json` stops the start.

#### Format

- **R2** (`config`). The JSON Schema
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json) defines the format of
  `webhooks.json`. A file that does not match the schema stops the start.
- **R3** (`config`). A member of `webhooks.json` that the schema does not define, at any level, stops the start, and the
  error names the member.
- **R4** (`config`). The member `version` of `webhooks.json` is a whole number. The service reads version 1, and any
  other version stops the start.
- **R5** (`config`). A change to the format that adds an optional member keeps the version. A change that removes a
  member or gives it another meaning raises the version.

#### Receivers of an event

- **R6** (`delivery`). The service sends each event of a parcel to the endpoint of every entry for the parcel's shop
  that lists the type of the event in `events` and does not set `enabled` to `false`. An endpoint that is switched off
  under ADR-0007 R1 receives no event. This exception holds only while ADR-0007 R1 binds the change.

### Implementation notes

Adds no requirement. A file with one endpoint looks like this:

```json
{
  "version": 1,
  "endpoints": [
    {
      "shop": "example-shop",
      "url": "https://shop.example/webhooks",
      "events": ["parcel.created", "parcel.delivered"]
    }
  ]
}
```

Many JSON Schema validators check `format` only when that is switched on. Switch it on so that the validator checks
`url` in full.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This is the earlier answer. With 40 shops, nobody can read the
  variables any more. Rejected by R1.

## Consequences

Negative:

- An installation that has its endpoints in environment variables has to move them to `webhooks.json` before the
  upgrade. Without the file, the service stops the start (R1).
- One mistake in the entry of one shop stops the start for all shops (R2, R3). In return, a typo is found at start.
- An older release stops the start on a file that uses a newer optional member, although the version is the same (R3,
  R5). A rollback can therefore require an edit of the file.

Follow-ups:

- When this record is accepted, add the line "ADR-0008 R6 replaces ADR-0001 R1" with a link to this record under
  **Related ADRs** of ADR-0001.

## Open points

- **O1.** Does a missing `webhooks.json` stop the start, as R1 assumes, or does the service start without endpoints? The
  approvers of this record decide. Affects R1.
- **O2.** Does a new required member raise the version? The answers are to raise it, because every existing file stops
  matching the schema, or to keep it. The approvers of this record decide. Affects R5.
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

Both decisions from the meeting are in the records, except the `/ping` check, which I left out and explain below. ADR-0005 has the new retry schedule, and the new ADR-0008 covers `webhooks.json`. Both are `Proposed`.

**What the new retry schedule changed**

- **ADR-0005 R2** is edited in place, because the record is still `Proposed`. The last retry falls 23 hours 35 minutes after the first attempt, and the delivery is marked as failed at 24 hours.
- **ADR-0006 R2** and its Context gave 31 minutes as the limit. `retrying` now lasts until the delivery succeeds or is marked as failed, which includes the 25 minutes after the last retry.
- **ADR-0007** relied on the old half hour in its Context and Justification, so I corrected both. ADR-0007 R1 still says 3 events.
- **ADR-0002** still says in its Context that a webhook is retried for "about half an hour". I left it alone because it is accepted. Its rules still hold, and the longer period strengthens its reason. The sentence can get an editorial fix once ADR-0005 is accepted.

**What to know about ADR-0008**

- The schema is in its own file, `internal/config/webhooks.schema.json`, unchanged from your notes. The record links to it, so a compatible change to the format needs no new record.
- `events` and `enabled` mean that an endpoint no longer receives every event, which the accepted ADR-0001 R1 requires. ADR-0008 R6 therefore replaces ADR-0001 R1 once ADR-0008 is accepted. ADR-0001 stays as it is until then.

**The `/ping` check is not in the records.** It is a separate decision: it asks every shop to provide a new URL, while ADR-0008 is about where the endpoints are stored. It would also hold back events that ADR-0001 R1, and later ADR-0008 R6, require the service to send. I suggest a record of its own.

**Questions**

1. Should ADR-0007 R1 still wait for 3 failed events? One failed event now means 24 hours without a successful delivery. This is ADR-0007 O1.
2. Should a missing `webhooks.json` stop the start? I assumed yes, so that an upgrade without the file does not silently stop all webhooks. This is ADR-0008 O1.
3. Does a new required member raise the version? Your notes cover only optional, removed, and changed members. This is ADR-0008 O2.
4. Shall I write the record for `/ping`? If so:
   - What happens to an endpoint that does not answer, and to its events in the meantime?
   - Is the ping sent only at start, or repeated?
   - Does the service need `uptime`, or is `status` enough?

The open points block acceptance of ADR-0007 and ADR-0008 until they are settled.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2, and
  ADR-0008 R2 adds the timestamp header.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

The signature of ADR-0003 R2 is an HMAC-SHA1 of the request body alone. This has caused two problems:

- A shop's auditor no longer accepts SHA-1.
- In November 2026 somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days later. The
  signature was still right, because it does not cover the time of the webhook.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256, and send the timestamp in a header.

### Rules

#### Signature

- **R1** (`signing`). The signature of each webhook is the HMAC-SHA256
  ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)) of the value of the header `X-Parcel-Timestamp`, a dot, and the
  request body, in lowercase hexadecimal.
- **R2** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which the service sends this
  attempt, in whole seconds since 1970-01-01T00:00:00Z.

### Implementation notes

Adds no requirement. For the timestamp `1767225600` and the body `{}`, the signed bytes are `1767225600.{}`.

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have to change less. It addresses the repeated webhook,
  but the auditor would still not accept the signature. Rejected by R1.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not done so when R1 takes effect sees a
  wrong signature on every webhook.
- A shop detects a repeated webhook only if it also checks the age of the timestamp (R2). The service cannot enforce
  that check.

Follow-ups:

- @shop-support tells every shop to check the signature of R1 and to refuse a webhook whose timestamp is too old (R2).
- The platform team replaces the key length of ADR-0004 R3, which does not fit the new hash.
- When this record is accepted, add the line "ADR-0008 R1 replaces ADR-0003 R2, and ADR-0008 R2 adds the timestamp
  header" with a link to this record under **Related ADRs** of ADR-0003.

## Open points

- **O1.** Which time does the timestamp hold? R2 assumes the time of the attempt, so that a retry gets a new timestamp
  and a new signature. The other answer is the time of the event, with which a late retry looks like a repeated webhook.
  The approvers of this record decide. Affects R2.
- **O2.** How do the shops move to the new signature? R1 assumes that it changes for all shops in one release. The other
  answers are to switch shop by shop, or to send the old and the new signature side by side for a time. The approvers of
  this record decide. Affects R1.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R1 replaces ADR-0003 R2, and ADR-0008 R2 adds the `X-Parcel-Timestamp` header. ADR-0003 is accepted, so it stays as it is and remains in force until ADR-0008 is accepted. It then gets a line that points to the new record.

**Left out: "a shop cannot fake a webhook to another shop".** Accepted rules already ensure this: ADR-0003 R3 covers the separate keys, and ADR-0004 R2 covers what an upgrade does with them. Neither changes, so a second copy in ADR-0008 would add nothing.

**Key length.** This is a follow-up for the platform team. ADR-0004 is accepted, so changing ADR-0004 R3 takes a new record. That record also has to say what happens to existing keys: ADR-0004 R2 keeps them on an upgrade, so a new length alone would reach only shops added later.

**Questions**

1. Is the timestamp the time of each attempt or the time of the event? I assumed the attempt, so that a late retry does not look like a repeated webhook. This is ADR-0008 O1.
2. Do all shops switch in one release? I assumed so because your notes mention no transition. Any shop that is not ready would then see a wrong signature on every webhook. The alternatives are to switch shop by shop or to send both signatures for a time. This is ADR-0008 O2.
3. What age of timestamp should @shop-support tell the shops to refuse? The new signature does not stop a repeated webhook unless the shop checks the age, so the shops need a number.

The first two questions are open points and block acceptance until they are settled.
