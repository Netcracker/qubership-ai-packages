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
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt, and then every
  30 minutes. When a delivery has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

Retrying for 24 hours lets a delivery succeed after an outage that lasts a whole night (R2).

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before.** This earlier schedule gave up 31 minutes after the
  first attempt, so an outage of a few hours lost events. R2 replaces it.

## Consequences

Negative:

- While an endpoint is down, its events stay in the outbox table for up to 24 hours, and each gets up to 49 attempts.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer for a failing delivery is not final until the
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

Some shops close and leave their endpoint registered. The service retries an event for such a shop as ADR-0005 R2
describes, and does so again for every new event.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

## Open points

- **O1.** Is 3 still the right count? It was chosen so that a restart of a shop's server would not switch off the
  endpoint, at a time when an event was tried for about half an hour. The answers are to keep 3 or to set another count.
  The team decides. Affects R1.
````

### File: docs/adr/0008-register-endpoints-in-a-versioned-file.md

````markdown
# Register the endpoints in a versioned file and ping each before use

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R8 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are set in environment variables, which nobody can read any more with 40 shops. The operator edits the
endpoints by hand. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will register the endpoints in `webhooks.json`, a file with a versioned format, and use an endpoint from it only once
the endpoint answers a ping.

### Terms

- **stops the start**: the process exits before it serves a request.

### Rules

#### File

- **R1** (`config`). The service reads the endpoints at start from `webhooks.json` and from no other source. A missing
  file stops the start.
- **R2** (`config`). The format of `webhooks.json` is defined in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json). A file that fails validation
  against it for a reason that R3 and R4 do not cover stops the start.
- **R3** (`config`). The service reads version 1 of the format. Any other `version` stops the start.
- **R4** (`config`). A member that the format does not define stops the start, and the error names the member.
- **R5** (`config`). A change to the format that removes a member or gives a member another meaning raises `version`. A
  change that adds an optional member keeps `version`.

#### Endpoints

- **R6** (`delivery`). The service sends no event to an endpoint whose `enabled` is `false`. An endpoint without
  `enabled` is enabled.
- **R7** (`delivery`). Before the service uses an endpoint from `webhooks.json`, it sends `GET <url>/ping`. It uses the
  endpoint only once the endpoint answers `{"status":"ok","uptime":<seconds>}`.
- **R8** (`delivery`). The service sends each event of a parcel to every endpoint whose `shop` is the shop of the parcel
  and whose `events` lists the type of the event. An endpoint that R6 or R7 excludes is left out. An endpoint that is
  switched off under ADR-0007 R1 is left out too, an exception that holds only while ADR-0007 R1 binds the change.

### Justification

Rejecting an unknown member makes a misspelled `enabled` visible at the next start (R4).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Nobody can read them with 40 shops. R1 rejects this.

## Consequences

Negative:

- One invalid entry stops the start of the service for every shop (R2, R4).
- An endpoint that does not answer the ping as R7 requires gets no events, including an endpoint that works today.
- A new optional member keeps `version` (R5), so an older release rejects a file that uses the member (R4). A rollback
  then needs an edit of the file.

Follow-ups:

- Before the release, each shop adds the ping response to its endpoint, and the operator writes `webhooks.json`.
- When this record is accepted, ADR-0001 gains this line under **Related ADRs**: ADR-0008 R8 replaces ADR-0001 R1.

## Open points

- **O1.** What does an installation that uses environment variables get on upgrade? R1 assumes that the service ignores
  the variables and stops the start without the file. The other answer is to read the variables for a transition period.
  The team decides. Affects R1.
- **O2.** Does an invalid value, such as a `url` without `https://`, stop the start? R2 assumes that it does. The other
  answer is to skip that endpoint. The team decides. Affects R2.
- **O3.** When does the service ping again after a failed ping, and what happens to events in the meantime? The service
  can hold them until the endpoint answers, or not send them at all. The team decides. Affects R7 and R8.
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

Both items are in the records. ADR-0005 R2 has the new schedule, and the endpoint file is ADR-0008 (`Proposed`), with your schema saved as `internal/config/webhooks.schema.json`.

**Other records affected by the new schedule**
- **ADR-0006:** I removed the 31-minute figures from its Context and from ADR-0006 R2.
- **ADR-0007:** its reason for "3 events in a row" assumed half an hour of retries. I removed that justification and added ADR-0007 O1. **Do you want to keep 3?**
- **ADR-0002:** its Context still says "about half an hour". It is accepted, so I left it unchanged; its rules still work.

**Things I added that your notes did not say, so please check them**
- ADR-0008 R6 and ADR-0008 R8 spell out what `enabled`, `shop`, and `events` do.
- ADR-0008 R8 replaces ADR-0001 R1. That rule sends events to every registered endpoint, which conflicts with skipping disabled or unpinged ones.
- ADR-0008 R1 allows no source other than the file, and a missing file stops the start.

**Questions that block accepting ADR-0008**
1. Should the service still read the environment variables for a while after the upgrade?
2. Should an invalid value stop the start, or only skip that endpoint?
3. When is a failed ping retried, and are events held or dropped in the meantime?

Also check these two points:
- Every shop has to add `/ping` before the release, or it gets no events. Who tells them?
- JSON Schema 2020-12 validators usually do not enforce `"format": "uri"` unless you turn that on.

## Request 2

### File: docs/adr/0008-sign-webhooks-with-hmac-sha256-and-a-timestamp.md

````markdown
# Sign each webhook with HMAC-SHA256 over a timestamp and the body

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2,
  and ADR-0008 R1 is added.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November 2026, somebody sent a recorded `parcel.delivered` webhook to a
shop a second time, eight days later. The signature was still valid, because it covered the body alone.

## Decision

We will sign each webhook with HMAC-SHA256 over the time it is sent and its body, and send that time in a header.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time the request is sent, in seconds
  since 1970.
- **R2** (`signing`). For every shop, the signature in `X-Parcel-Signature` is the
  [HMAC](https://www.rfc-editor.org/rfc/rfc2104)-SHA256 of the value of `X-Parcel-Timestamp`, a dot, and the request
  body, in lowercase hexadecimal.

### Justification

Because the signature covers the timestamp (R2), a sender without the key cannot give a recorded webhook a newer time. A
shop stops a replay by rejecting a webhook whose timestamp is too old.

### Alternatives considered

- **A1. Add the timestamp and stay with SHA-1.** Shops would have less to change. This stops the replay, but the auditor
  still does not accept SHA-1. R2 rejects this.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not changed it cannot verify any webhook
  after the upgrade (R2).
- A shop that checks the signature but not the age of the timestamp still accepts a replayed webhook.

Follow-ups:

- @shop-support tells every shop how to check the new signature and to reject an old timestamp.
- The platform team changes the length of the generated keys, set by ADR-0004 R3, to fit SHA-256.
- When this record is accepted, ADR-0003 gains this line under **Related ADRs**: ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 is added.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` hold on a retried delivery? R1 assumes the time of each attempt, so that
  a shop can reject old timestamps without rejecting retries. The other answer is the time of the first attempt. The
  team decides. Affects R1 and R2.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R2 replaces ADR-0003 R2, and ADR-0003 stays unchanged until ADR-0008 is accepted.

**Questions**
1. **Does each retry get a new timestamp?** I assumed so (ADR-0008 O1, which blocks acceptance).
2. **How old a timestamp should shops reject?** The new header stops a replay only if the shop checks its age, so @shop-support needs a number to give them.
3. **Is a hard switch intended?** As written, shops get only the new signature from the upgrade on. Any shop that has not changed its code by then cannot verify its webhooks. If you want a transition period, the record needs a rule for it.

**Left out of the record**
- "A shop cannot fake a webhook to another shop, also after a chart upgrade" gets no new rule. ADR-0003 R3 and ADR-0004 R2 already require it.

**For the platform team**
- ADR-0004 R3 is in an accepted record, so changing the key length takes a new record.
- Because of ADR-0004 R2, existing shops keep their current keys after an upgrade. A new default length alone does not lengthen them. RFC 2104 strongly discourages keys shorter than the hash output, which is 32 bytes for SHA-256.
