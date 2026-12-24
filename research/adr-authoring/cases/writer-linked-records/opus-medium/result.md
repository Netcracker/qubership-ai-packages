## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

### Related ADRs

- [ADR-0002: Keep each event in an outbox table until it is delivered](0002-keep-events-in-an-outbox.md)

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down, for a moment or for hours. In
December 2026, the server of one shop was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. When the delivery has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before it.** This was the earlier answer of this record. The
  last retry ran 31 minutes after the first attempt, too early for a server that is down for a night. Rejected by R2.

## Consequences

Negative:

- An event can reach a shop up to 30 minutes after its endpoint is back (R2). In return, an outage of a night loses no
  events.
- The row deletion of ADR-0002 R2 can come 24 hours after the first attempt, so the outbox table grows while an
  endpoint is down (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is final only when the delivery has succeeded or
is marked as failed (ADR-0005 R2).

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

R1 counts events that are marked as failed, not single attempts. A restart of the shop's server ends well within the
retry period of ADR-0005 R2, so it does not count towards switching the endpoint off.

## Open points

- **O1.** Does R1 keep the count of 3? The count was chosen when a restart of the shop's server could make a single event
  fail. With the retry period of ADR-0005 R2, a single failed event already shows a long outage. The answers are to keep
  3 or to switch the endpoint off at the first failed event. The team decides. Affects R1.
````

### File: docs/adr/0008-read-endpoints-from-a-versioned-file.md

````markdown
# Read the endpoints from a versioned file and ping each one before use

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R6 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints of 40 shops are in environment variables of the service. A typo in the setting `enabled` once kept an
endpoint running for a week, because nothing reported it.

## Decision

We will read the endpoints at start from `webhooks.json`, a versioned file that the operator edits by hand, and use an
endpoint once it has answered a ping.

### Terms

- **endpoint**: one item of `endpoints` in `webhooks.json`.
- **stops the start**: the process exits with an error before it sends a request to any endpoint. A parser meets this by
  returning an error.

### Rules

#### File

- **R1** (`config`). At start, the service reads the endpoints from `webhooks.json` and from no other source. A missing
  `webhooks.json` stops the start, and the error names the file.
- **R2** (`config`). The format of `webhooks.json` is defined in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json). A file that does not match the
  schema, such as one with a member that the schema does not define, stops the start, and the error names the member at
  fault.

#### Version

- **R3** (`config`). The service reads version 1 of the format. A `webhooks.json` with any other `version` stops the
  start.
- **R4** (`config`). A change to the format that adds an optional member keeps the `version`. A change that removes a
  member or gives it another meaning raises the `version`.

#### Use of an endpoint

- **R5** (`delivery`). After each start, the service sends `GET <url>/ping` to an endpoint before it sends any webhook to
  it, where `<url>` is the `url` of the endpoint. The service sends webhooks to the endpoint only once it has answered
  with the JSON object `{"status":"ok","uptime":<seconds>}`, where `<seconds>` is a number.
- **R6** (`delivery`). The service sends each event of a parcel to every endpoint whose `shop` is the shop of the parcel
  and whose `events` contains the type of the event. An endpoint with `enabled` set to `false` gets no event, and an
  endpoint that has not passed the ping of R5 gets none until it has. An endpoint that is switched off under ADR-0007 R1
  gets no event either; this exception holds only while ADR-0007 R1 binds the change.

### Implementation notes

Adds no requirement. A file with one endpoint looks like this:

```json
{
  "version": 1,
  "endpoints": [
    {
      "shop": "example-shop",
      "url": "https://shop.example/parcels",
      "events": ["parcel.delivered", "parcel.returned"],
      "enabled": true
    }
  ]
}
```

To migrate an installation, write one item for each endpoint that is in its environment variables, and put the file in
place before the upgrade.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This is the earlier answer. With 40 shops, nobody can read the
  variables any more. Rejected by R1.

## Consequences

Negative:

- An installation that has its endpoints only in environment variables does not get past the start after the upgrade
  until the operator writes `webhooks.json` (R1).
- One mistake in the file stops the service for every shop (R2). In return, the operator learns of a typo at the start.
- A release that does not know a new optional member stops at a file that uses it, although the `version` is the same
  (R2, R4). The operator has to upgrade the service before using the member, and remove the member before going back to
  an older release.
- A shop whose endpoint does not answer `/ping` gets no webhooks (R5).

Follow-ups:

- Ask every shop to answer `GET <url>/ping` before the upgrade.
- When this record is accepted, add under **Related ADRs** of ADR-0001 that ADR-0008 R6 replaces ADR-0001 R1.

## Open points

- **O1.** What happens when `webhooks.json` is missing? R1 assumes that it stops the start. The other answer is to start
  without endpoints. The team decides. Affects R1.
- **O2.** What happens when an endpoint does not give the answer of R5? The service can repeat the ping at a fixed
  interval, which then needs a value, or leave the endpoint unused until the next start. The events of that time can be
  kept and sent later, or dropped. The team decides. Affects R5 and R6.
- **O3.** Do `shop` and `events` select what an endpoint gets? R6 assumes that they do. The other answer is that the
  endpoint gets every event of the shop's parcels, whatever `events` contains. The team decides. Affects R6.
- **O4.** Does a new required member raise the `version`? It makes every existing file invalid, and R4 does not cover it.
  The answers are yes and no. The team decides. Affects R4.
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

Both decisions are in the records. I changed ADR-0005 in place, because it is still `Proposed`, and wrote the new record as ADR-0008, also `Proposed`.

**The new retry schedule**

- **ADR-0005:** ADR-0005 R2 has the new schedule. The night outage is in the Context, and the old schedule is kept as a rejected alternative.
- **ADR-0006:** the Context and ADR-0006 R2 named the old 31 minutes. A delivery now shows `retrying` until it succeeds or is marked as failed.
- **ADR-0007:** the Context and Justification relied on the old half hour, so I rewrote them. ADR-0007 R1 is unchanged.
- **ADR-0002:** I left it alone because it is accepted. Its Context still says that a failed webhook is tried again for "about half an hour". Its rules still hold, but rows of undelivered events now stay in the outbox for up to 24 hours.

**The endpoint file (ADR-0008)**

- **Schema:** your schema is unchanged, in `internal/config/webhooks.schema.json`. The record points to it, so a new optional member needs no new record. The code still has to load it.
- **ADR-0001:** ADR-0001 R1 sends each event to every endpoint "registered for it", which leaves `events`, `enabled`, and the ping unclear. ADR-0008 R6 replaces it once ADR-0008 is accepted. Until then, ADR-0001 R1 applies and that file stays as it is.

**Questions**

1. Should ADR-0007 R1 still wait for 3 failed events? One failed event now already means 24 hours without a successful delivery (ADR-0007 O1).
2. Should a missing `webhooks.json` stop the start? I assumed yes (ADR-0008 O1).
3. What happens when an endpoint fails the ping: is the ping repeated, how often, and are the events of that time kept? This matters because the service restarts several times a day and pings after each start (ADR-0008 O2).
4. Do `shop` and `events` decide which events an endpoint gets? I assumed yes (ADR-0008 O3).
5. Does a new required member raise the version? Your notes cover only optional, removed, and changed members (ADR-0008 O4).
6. Why do you want the ping? The notes give no reason, so the record has none.
7. Should the ping have its own record? I kept it in ADR-0008 as you asked, but it puts a demand on the shops and may change for other reasons than the file. If so, I would move ADR-0008 R5 there.

Questions 1 to 5 are open points, so they block acceptance of the record they are in.

## Request 2

### File: docs/adr/0008-sign-the-timestamp-with-hmac-sha256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 is added.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

The auditor of a shop no longer accepts SHA-1, which the signature of ADR-0003 R2 uses.

In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
first. The signature was still right, because it covers the request body alone.

## Decision

We will send a timestamp with each webhook and sign the timestamp and the request body with HMAC-SHA256.

### Terms

- **HMAC-SHA256**: the HMAC that [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines, with SHA-256 as its hash
  function.

### Rules

#### Timestamp

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time of the delivery attempt, in whole
  seconds since 1970-01-01T00:00:00Z.

#### Signature

- **R2** (`signing`). The signature of a webhook is the HMAC-SHA256 of the value of its `X-Parcel-Timestamp` header, a dot
  (`.`), and the request body, in this order, in lowercase hexadecimal.

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have to change less. It would let a shop detect a
  repeated webhook, but the auditor would still not accept the signature. Rejected by R2.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not done so by the time the service
  changes finds every signature wrong (R2).
- A shop detects a repeated webhook only if it also refuses an old timestamp. A webhook that is repeated within the age
  that the shop accepts still passes the check (R1, R2).

Follow-ups:

- @shop-support tells every shop to check the new signature and to refuse a webhook with an old timestamp.
- The platform team replaces ADR-0004 R3 in a record of its own, because the default key length there is shorter than the
  32 bytes of a SHA-256 hash. RFC 2104 advises against a key shorter than the hash.
- When this record is accepted, add under **Related ADRs** of ADR-0003 that ADR-0008 R2 replaces ADR-0003 R2 and that
  ADR-0008 R1 is added.

## Open points

- **O1.** Which time does the timestamp hold when a delivery is retried? R1 assumes the time of each attempt, so that a
  late retry does not look like an old webhook. The other answer is the time of the first attempt. The team decides.
  Affects R1.
- **O2.** How do the shops move to the new signature? R2 assumes that all webhooks change at once. The other answer is a
  transition in which a shop can still get the old signature until it has changed its code. The team decides. Affects R2.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R2 replaces ADR-0003 R2, and ADR-0008 R1 adds the timestamp header. ADR-0003 is accepted, so its file stays as it is and ADR-0003 R2 applies until ADR-0008 is accepted. ADR-0003 then gets a link back, which is listed as a follow-up.

**What to know before you approve it**

- **The timestamp alone does not stop a repeated webhook.** The shop also has to refuse old timestamps. I added that to what @shop-support tells the shops.
- **One note is not in the record.** That a shop cannot fake a webhook to another shop, also after an upgrade of the chart, already follows from ADR-0003 R3 and ADR-0004 R2. Both stay in force, so a new rule would only repeat them.
- **The key length needs a record from the platform team.** ADR-0004 R3 is accepted, so changing its default takes a new record. A new default does not reach existing shops, because ADR-0004 R2 keeps their keys. The platform team should decide whether to replace those too.

**Questions**

1. When a delivery is retried, does the timestamp hold the time of that attempt or of the first one? I assumed that attempt (ADR-0008 O1).
2. Do all shops change at once, or is there a transition? I assumed all at once, so a shop that is not ready would find every signature wrong from that moment (ADR-0008 O2).
3. How old may a timestamp be before a shop should refuse the webhook? @shop-support needs a number to give the shops.

The first two are open points and block acceptance.
