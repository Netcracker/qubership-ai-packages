## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time. A shop's endpoint is sometimes down for a moment and sometimes for hours: in
December 2026, a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. A delivery that has not succeeded 24 hours after the first attempt is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before, and then give up.** This was the earlier answer of
  this record. Rejected by R2: the last retry comes 31 minutes after the first attempt, so every event sent early in a
  night-long outage is lost.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is final only when the retries of ADR-0005 R2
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

Some shops close and leave their endpoint registered. The service goes through all the retries of ADR-0005 R2 before it
gives up on an event, and does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An event is marked as failed only when the retries of ADR-0005 R2 have ended. An endpoint that fails three events in a
row has therefore been failing for at least that long, which a restart of the shop's server does not explain (R1).

## Open points

- **O1.** Is 3 still the right number of events? It was chosen so that a restart of the shop's server does not switch
  off an endpoint, and under ADR-0005 R2 a restart no longer makes even one event fail. The answers are to keep 3, or to
  switch off the endpoint at the first event marked as failed. The team that approves this record decides. Affects R1.
````

### File: docs/adr/0008-read-the-endpoints-from-a-file.md

````markdown
# Read the endpoints from a versioned `webhooks.json` and ping each one before use

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)

## Context

The service sends webhooks to the endpoints of 40 shops. An operator maintains the endpoints by hand. A typo in the
setting `enabled` once kept an endpoint running for a week, because nothing reported the unknown name.

## Decision

We will read the endpoints from the file `webhooks.json`, whose format has a version and a schema, and ping each
endpoint before we use it.

### Terms

- **stops the start**: the process exits with an error before it sends a webhook or serves a request. A parser meets
  this by returning an error.
- **the schema**: the JSON Schema in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json), which defines the members of
  `webhooks.json` and their values.

### Rules

#### Source

- **R1** (`config`). At start, the service reads the endpoints from `webhooks.json` and from no other source.
- **R2** (`config`). A missing `webhooks.json` stops the start, and the error names the file.

#### Format

- **R3** (`config`). The service reads version 1 of the format. A `webhooks.json` whose `version` has any other value
  stops the start.
- **R4** (`config`). A member of `webhooks.json` that the schema does not define, at any level of the file, stops the
  start, and the error names the member.
- **R5** (`config`). A `webhooks.json` that breaks the schema in a way that neither R3 nor R4 covers stops the start,
  and the error names the member at fault.
- **R6** (`config`). A change of the format that removes a member or gives a member another meaning raises the version.
  A change that only adds an optional member keeps the version.

#### Use of an endpoint

- **R7** (`config`). An endpoint in `webhooks.json` is registered, in the sense of ADR-0001 R1, for the events that its
  `events` member lists. An endpoint whose `enabled` is `false` is registered for no event.
- **R8** (`delivery`). The service sends events to an endpoint only after it has sent `GET <url>/ping`, where `<url>` is
  the `url` of the endpoint, and has received the answer `{"status":"ok","uptime":<seconds>}`, where `<seconds>` is a
  number.

### Implementation notes

Adds no requirement. To migrate an installation, write the endpoints from its environment variables to `webhooks.json`
before the upgrade, and validate the file against the schema.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This is the earlier answer. Rejected by R1: with 40 shops, nobody
  can read the variables any more.

## Consequences

Negative:

- An installation that is upgraded without a `webhooks.json` stops at the start (R2). In return, the shops do not
  silently stop getting events.
- An older release of the service can reject a file that has the version it reads: a new optional member keeps the
  version (R6), and the older release does not know the member (R4). An operator who rolls back a release may have to
  remove such a member first. In return, a typo never goes unnoticed.
- A shop whose endpoint does not serve `/ping` gets no events after the upgrade (R8).

Follow-ups:

- Tell every shop to serve `/ping` below the URL of its endpoint.

## Open points

The team that approves this record decides each point.

- **O1.** What happens to an event that occurs before the endpoint has answered the ping? Either the event waits and is
  sent after the answer, or the endpoint is registered only from its answer on and never gets the event. Affects R7 and
  R8.
- **O2.** When is the ping sent? The rules assume that the service pings each endpoint after every start. The other
  answer is to ping an endpoint only when it is new in the file or its `url` has changed. For either answer, the time
  after which an unanswered ping is repeated is open too. Affects R8.
- **O3.** Does a missing file stop the start? The rules assume that it does. The other answer is to start with no
  endpoints. Affects R2.
- **O4.** Does every other breach of the schema, such as a missing `url`, stop the start? The rules assume that it does.
  The other answer is to skip the endpoint at fault and report it. Affects R5.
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

Both points from the meeting are in the records. ADR-0005 R2 has the new retry schedule, and the new ADR-0008 covers `webhooks.json`. ADR-0008 is `Proposed`, and its open points block acceptance.

**Retry schedule**

- I edited ADR-0005 in place because it is still `Proposed`. The old schedule is now ADR-0005 A1, with the reason it lost.
- ADR-0006 and ADR-0007 repeated the old half hour, so I corrected them too:
  - ADR-0006: the Context and ADR-0006 R2 no longer say 31 minutes.
  - ADR-0007: the Context and the Justification now refer to ADR-0005 R2.
- ADR-0002 is accepted, so I left it alone. Its Context still says that a failed webhook "is tried again for about half an hour". Its rules still hold. Once ADR-0005 is accepted, I suggest this editorial fix: "is tried again until its delivery succeeds or is marked as failed".
- Undelivered events now stay in the outbox table for up to 24 hours, so expect it to grow during an outage.

**Endpoint file**

- The format is in `internal/config/webhooks.schema.json`, and ADR-0008 refers to it. A new optional member then needs no new record. No code or test loads the schema yet.
- ADR-0008 R7 is my reading of `events` and `enabled`. It says which endpoints count as registered, so a disabled endpoint does not contradict ADR-0001 R1.
- An older release rejects a file that uses a newer optional member, even though the version is the same. This follows from ADR-0008 R4 and ADR-0008 R6, and the record lists it as a cost.

**Questions**

1. Should 3 failed events still switch off an endpoint? The number was meant to ignore a server restart, but now even one failed event means 24 hours of failed attempts (ADR-0007 O1).
2. What happens to events that occur before an endpoint has answered the ping (ADR-0008 O1)?
3. Is the ping sent after every start, and when is an unanswered one repeated (ADR-0008 O2)? The service restarts several times a day, so a shop that is down at that moment is affected.
4. Should a missing file (ADR-0008 O3) and any other schema error, such as a missing `url` (ADR-0008 O4), stop the start? I assumed yes for both.
5. Why do you want the ping, and who tells the 40 shops to serve `/ping`? The notes give no reason, so the record has none.
6. Should the ping get its own record? I kept it in ADR-0008 as you asked, but it is a contract with the shops and may change for other reasons than the file format. I would split it out.

I also noticed an older conflict that I did not change. ADR-0007 R1 switches off an endpoint, while the accepted ADR-0001 R1 sends each event to every registered endpoint. ADR-0001 R1 needs a replacement that allows for this before ADR-0007 is accepted.

## Request 2

### File: docs/adr/0008-sign-the-timestamp-and-body-with-sha-256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds a header with a timestamp.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)

## Context

ADR-0003 R2 signs the request body alone, with HMAC-SHA1. Two problems came up:

- The auditor of a shop no longer accepts SHA-1.
- In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
  first. The signature was still right, because it covers the body alone.

## Decision

We will send a timestamp with each webhook and sign the timestamp and the request body with HMAC-SHA256.

### Rules

#### Timestamp

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which this attempt to
  deliver it is sent, in seconds since 1970-01-01T00:00:00Z.

#### Signature

- **R2** (`signing`). The signature in the header of ADR-0003 R1 is the
  [HMAC](https://www.rfc-editor.org/rfc/rfc2104)-SHA256 of the value of `X-Parcel-Timestamp`, a dot (`.`), and the
  request body, in this order and with nothing else between them. It is written in lowercase hexadecimal.

### Justification

Because the signature covers the timestamp, nobody without the key can give a recorded webhook a newer one. A shop can
therefore recognize an old webhook by its timestamp (R1, R2).

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have to change less. Rejected by R2: it stops the
  recorded webhook, but the auditor still does not accept SHA-1.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. Until a shop has done so, its check fails for every
  webhook (R2).
- The timestamp stops a recorded webhook only at a shop that refuses old timestamps. A webhook that is sent again within
  the age that the shop accepts still has a right signature.

Follow-ups:

- @shop-support tells every shop how to check the new signature and to refuse a webhook with an old timestamp.
- The platform team replaces the key length of ADR-0004 R3 with one that fits HMAC-SHA256.
  [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) discourages keys shorter than the output of the hash, which is 32
  bytes for SHA-256.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs**: ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds a header with a timestamp.

## Open points

The team that approves this record decides each point.

- **O1.** Does a retry get a new timestamp? The rules assume that it does, so that a shop that refuses old webhooks
  accepts a late retry. The other answer is that every attempt carries the time of the first one. Affects R1.
- **O2.** Do all shops change to the new signature at once? The rules assume that they do, with the release that brings
  it. The other answer is a transition period in which a shop can still check the old signature. Affects R2.
````

### Message to the user

I wrote ADR-0008, which replaces ADR-0003 R2. It is `Proposed`, and two open points block its acceptance. Until it is accepted, ADR-0003 R2 stays in force. I did not change ADR-0003, which gets its link back to ADR-0008 on acceptance.

**Questions**

1. Does a retry get a new timestamp (ADR-0008 O1)? I assumed yes. Otherwise, a shop that refuses old webhooks could also refuse a late retry.
2. Do all shops switch at once (ADR-0008 O2)? I assumed yes, because the notes mention no transition. In that case, the check of any shop that has not changed its code fails from the release on.
3. Which maximum age should @shop-support recommend to the shops? The timestamp stops a repeated webhook only if the shop refuses old ones, so the shops need this advice along with the new signature.

**Left out of the rules**

- **A shop cannot fake a webhook to another shop, also after an upgrade:** ADR-0003 R3 and ADR-0004 R2 already settle this, and ADR-0008 changes neither. A new rule would only repeat them.
- **The key length:** ADR-0008 lists it as a follow-up for the platform team. ADR-0004 is accepted, so the team needs a new record that replaces ADR-0004 R3. An upgrade keeps existing keys (ADR-0004 R2), so a new default length reaches only shops added later. The platform team should also decide what happens to the existing 20-byte keys. They still work with HMAC-SHA256, but they are shorter than RFC 2104 recommends.

ADR-0001 is linked under **Related ADRs** as background.
