## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down, for a moment or for hours. In one
case a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt, and from then on
  30 minutes after the attempt before it. When the delivery has not succeeded 24 hours after the first attempt, it is
  marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

Retries that last 24 hours cover a server that is down for a whole night (R2).

## Consequences

Negative:

- The outbox keeps the event of a failing delivery for up to 24 hours, so it grows while a shop is down (R2).
- A shop whose server comes back can wait up to 30 minutes for the next retry (R2).
- A shop that is down for more than 24 hours still loses events (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer can still change until the retries of ADR-0005 R2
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

Some shops close and leave their endpoint registered. The service retries each new event of such a shop for the whole
retry period of ADR-0005 R2 before it gives up.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

The count of 3 was chosen when one event was retried for about half an hour, so that a restart of the shop's server
would not switch the endpoint off (R1). O1 asks whether the count still fits the retry period of ADR-0005 R2.

## Open points

- **O1.** How many events in a row must be marked as failed before an endpoint is switched off? The answers under
  consideration are 3, as R1 has it, and 1, because one failed event now means that the retries of ADR-0005 R2 have
  ended without success. The team decides. Affects R1.
````

### File: docs/adr/0008-read-endpoints-from-a-versioned-file.md

````markdown
# Read the endpoints from a versioned `webhooks.json` file

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R8 replaces ADR-0001 R1. ADR-0008 R1,
  ADR-0008 R2, ADR-0008 R3, ADR-0008 R4, ADR-0008 R5, ADR-0008 R6, and ADR-0008 R7 are added.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are set in environment variables. With 40 shops, nobody can read them any more. A typo in `enabled` once
kept an endpoint running for a week.

## Decision

We will keep the endpoints in a versioned file, `webhooks.json`, which the operator edits by hand and which sets the
events each endpoint gets. The service will use an endpoint of the file once the endpoint answers a ping.

### Terms

- **endpoint**: an item of `endpoints` in `webhooks.json`.
- **schema**: the JSON Schema in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json).
- **stops the start**: the process exits before it serves a request.

### Rules

#### File

- **R1** (`config`). The service reads the endpoints from `webhooks.json` when it starts.
- **R2** (`config`). A `webhooks.json` whose `version` is not 1 stops the start.
- **R3** (`config`). A `webhooks.json` with a member that the schema does not define stops the start, and the error names
  the member.
- **R4** (`config`). A `webhooks.json` that is not JSON, or that fails validation against the schema for a reason other
  than those of R2 and R3, stops the start.
- **R5** (`config`). A change to the format that adds an optional member keeps the `version`. A change that removes a
  member or gives a member another meaning raises the `version`.
- **R6** (`config`). An installation that has its endpoints in environment variables and has no `webhooks.json`
  `<behavior on upgrade>`.

#### Use of the endpoints

- **R7** (`delivery`). Before the service uses an endpoint, it sends `GET <url>/ping`. The service uses the endpoint
  once the endpoint answers `{"status":"ok","uptime":<seconds>}`.
- **R8** (`delivery`). The service sends each event of a parcel to every endpoint that meets all of these conditions:
  its `shop` is the shop of the parcel, its `events` lists the type of the event, its `enabled` is true or absent, and
  the service uses it as R7 says. An endpoint that is switched off under ADR-0007 R1 is excepted while ADR-0007 R1 binds
  the change.

### Implementation notes

Adds no requirement. Validate the file against the schema before you decode it. `DisallowUnknownFields` of
`encoding/json` is not enough for R3, because `encoding/json` matches member names without regard to case and so accepts
`"Enabled"`.

### Justification

A file holds the endpoints in a form that the operator can read with 40 shops (R1). Rejecting an unknown member reports
a typo at the next start (R3). The `version` lets the service reject a file whose members it would read with the wrong
meaning (R2, R5).

## Consequences

Negative:

- A change to `webhooks.json` takes effect only at the next start (R1).
- One mistake in the file stops the service for every shop (R2, R3, R4).
- After a rollback, an older service stops the start on a file that uses a newer optional member, although the `version`
  is the same (R3, R5).
- A shop whose server does not answer the ping gets no events, including a shop that receives them today (R7).

Follow-ups:

- Each shop adds the `/ping` answer to its server.
- When this record is accepted, ADR-0001 gains a line under **Related ADRs**: ADR-0008 R8 replaces ADR-0001 R1.

## Open points

- **O1.** What does an installation with endpoints in environment variables and no `webhooks.json` get on upgrade? The
  answers under consideration: the start stops with an error that names `webhooks.json`, or the service reads the
  environment variables until the file exists. The team decides. Affects R6.
- **O2.** Does every other breach of the schema stop the start? R4 assumes that it does. The other answer under
  consideration is that the service skips the faulty endpoint and reports it. The team decides. Affects R4.
- **O3.** What happens to an event for an endpoint that has not answered the ping yet? The answers under consideration:
  the event waits in the outbox until the endpoint answers, or its delivery counts as failed and is retried. The team
  decides, together with how often the service pings again. Affects R7 and R8.
- **O4.** Does a new required member, or a new value in `events`, raise the `version`? The answers under consideration
  are yes and no. The team decides. Affects R5.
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

Both items are in: ADR-0005 R2 has the new schedule, and the endpoint file is a new record, ADR-0008 (`Proposed`).

**Other records the new schedule affected**
- ADR-0006 and ADR-0007 relied on the half hour, so I updated them. ADR-0006 R2 no longer states "at most 31 minutes".
- **Please decide:** is 3 still the right count in ADR-0007 R1? It was chosen to survive a server restart, which the 24-hour retries now cover. I added this as ADR-0007 O1.
- ADR-0002 still says "about half an hour" in its Context. It is accepted, so I left it; its rules still hold.
- I read "every 30 minutes" as 30 minutes after the previous attempt.

**Things to check in ADR-0008**
- **It conflicts with ADR-0001 R1**, which sends each event to every registered endpoint. `enabled`, `events`, and the ping all narrow that, so ADR-0008 R8 replaces it.
- **The ping can cut off shops on upgrade.** A shop without a `/ping` answer gets no events. Who tells the shops, and by when?
- **Why the ping?** The notes give no reason, so the record has none. The ping could also be its own record, since it is a contract with the shops and can change independently of the file format. I kept it with the file as you listed it.
- **Open points block acceptance:** ADR-0008 O1 (upgrade from environment variables), ADR-0008 O2 (other schema errors), ADR-0008 O3 (events before a ping answer), and ADR-0008 O4 (when the `version` goes up).

I put the schema in `internal/config/webhooks.schema.json` rather than in the record, so that adding an optional member doesn't need a new record. That file is in the `config` layer. If your reading guide asks for `Implements` and `Defers` trailers, this change needs them for any rule you want to declare or defer, and each `Defers` entry needs an existing issue.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha256.md

````markdown
# Sign the timestamp and body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R1 replaces ADR-0003 R2.
  ADR-0008 R2 and ADR-0008 R3 are added.
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1.

The signature covers the request body alone. In November, somebody sent a recorded `parcel.delivered` webhook to a shop
a second time, eight days later, and its signature was still valid.

### Goals

- **G1**. Sign with a hash that a shop's auditor accepts.
- **G2**. Let a shop detect a recorded webhook that is sent again later.
- **G3**. Keep the change that shops have to make small.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256 and send the timestamp in a header.

### Rules

#### Signature

- **R1** (`signing`). The value of `X-Parcel-Signature` is the HMAC-SHA256, keyed with the signing key of the shop, of
  these parts in order: the value of `X-Parcel-Timestamp`, a dot, and the request body. It is written in lowercase
  hexadecimal.
- **R2** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which that attempt is sent,
  in seconds since 1970.

#### Upgrade

- **R3** (`signing`). After an upgrade, an existing installation signs every webhook as R1 says and sends no HMAC-SHA1
  signature.

### Implementation notes

Adds no requirement. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) describes how an HMAC is computed. In Go, use
`crypto/hmac` with `sha256.New`.

### Justification

HMAC-SHA256 replaces the hash that the auditor rejects (R1, G1). Because the signature covers the timestamp, nobody
without the key can give a recorded webhook a newer time (R1, R2, G2).

### Alternatives considered

- **A1. Sign the timestamp and the body with HMAC-SHA1.** Shops would have less to change (G3), and they could detect a
  replay (G2). The auditor would still reject SHA-1 (G1).

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not changed it rejects every webhook
  after the upgrade (R1, R3).
- The timestamp stops a replay only where the shop rejects a webhook whose timestamp is too old. The service cannot
  enforce that check.

Follow-ups:

- @shop-support tells every shop to change the code that checks the signature, and to reject a webhook whose timestamp
  is too old.
- The platform team handles the length of the generated keys (ADR-0004 R3), which does not fit HMAC-SHA256.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs**: ADR-0008 R1 replaces ADR-0003 R2, and
  ADR-0008 R2 and ADR-0008 R3 are added.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` hold? R2 assumes the time at which each attempt is sent, so a retry gets
  a new timestamp and signature. The other answer under consideration is the time of the event, which stays the same
  across retries. The team decides. Affects R2.
- **O2.** Do shops get a transition period? R3 assumes a switch at the upgrade. The other answer under consideration is
  to send the HMAC-SHA1 signature in a second header for a limited time. The team decides. Affects R3.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R1 replaces ADR-0003 R2, and ADR-0003 otherwise stays in force.

**Please decide before acceptance**
- **Transition (ADR-0008 O2):** I assumed a hard switch. Every shop that hasn't updated its code by the upgrade rejects all webhooks, so @shop-support needs to reach them first. A period with both signatures avoids that, but check that the auditor would accept SHA-1 during it.
- **Timestamp (ADR-0008 O1):** I assumed the send time of each attempt. With the event time, a late retry would look like a replay.
- **Maximum age:** the replay from November is stopped only if the shop rejects old timestamps. Which maximum age should @shop-support recommend? A replay within that window still passes.

**Not turned into rules**
- **One shop faking a webhook to another:** ADR-0003 R3 (a key per shop) and ADR-0004 R2 (an upgrade keeps existing keys) already cover this, so I didn't restate it.
- **Key length:** I left it to the platform team, as a follow-up. RFC 2104 strongly discourages keys shorter than the hash output, which is 32 bytes for SHA-256, and ADR-0004 R3 defaults to 20. Because of ADR-0004 R2, existing keys keep their length through upgrades, so the platform team needs a plan for those too.
