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
December 2026, a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every
  30 minutes. A delivery that has not succeeded 24 hours after the first attempt is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

Retries over 24 hours let an event reach a server that is down for a whole night (R2).

## Consequences

Negative:

- An event whose first attempt fails arrives at least 5 minutes late, even if the endpoint is down only for a moment
  (R2).
- An endpoint that stays down gets up to 49 attempts for each event (R2).
- The outbox table holds more rows during an outage, because a row can stay for 24 hours until its delivery ends
  (ADR-0002 R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. For a delivery whose first attempt failed, the answer can
stay open until the retries of ADR-0005 R2 end.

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

Requiring several failed events guards against switching off an endpoint after a single failure (R1). The count of 3
was chosen when one event was tried for about half an hour, and O1 asks whether it still fits.

## Open points

- **O1.** Is 3 still the right count for R1? Under ADR-0005 R2, one failed event already means that its delivery did not
  succeed for 24 hours. Events sent close together also fail close together, so one long outage can reach the count.
  The answers under consideration are to keep 3, to lower the count, or to require a minimum time without a successful
  delivery. The team decides. Affects R1.
````

### File: docs/adr/0008-read-endpoints-from-a-versioned-file.md

````markdown
# Read the endpoints from a versioned `webhooks.json` file

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R7 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are configured in environment variables, which nobody can read any more with 40 shops. An operator
maintains the endpoints by hand. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read the endpoints at start from a versioned file, `webhooks.json`, that the operator edits by hand, and send
events to an endpoint of the file only after it passes a ping.

### Terms

- **stops the start**: the process exits before it serves a request.

### Rules

#### File

- **R1** (`config`). At start, the service reads its endpoints from `webhooks.json`. A file that is not valid against
  `internal/config/webhooks.schema.json` stops the start.
- **R2** (`config`). Where a member that the schema does not define makes `webhooks.json` invalid, the error names that
  member.
- **R3** (`config`). The `version` of `webhooks.json` is a whole number, and the service reads version 1. Any other
  `version` stops the start.
- **R4** (`config`). Where `webhooks.json` is missing at start, the service <outcome for a missing file>.

#### Changes to the format

- **R5** (`config`). A change to the schema that adds an optional member keeps the `version`. A change that removes a
  member or gives a member another meaning raises the `version`.

#### Endpoints

- **R6** (`delivery`). Before the service uses an endpoint of `webhooks.json`, it sends `GET <url>/ping`, where `<url>`
  is the `url` of the endpoint. The endpoint passes the ping once it answers `{"status":"ok","uptime":<seconds>}`.
- **R7** (`delivery`). The service sends each event of a parcel to every endpoint of `webhooks.json` that meets all of
  these conditions, and to no other endpoint:
  1. its `shop` is the shop of the parcel;
  2. its `events` lists the event;
  3. its `enabled` is `true` or absent;
  4. it has passed the ping of R6;
  5. while ADR-0007 R1 binds the change, it is not switched off under ADR-0007 R1.

### Implementation notes

Adds no requirement. Embed the schema in the binary and validate the file with it before decoding. JSON Schema draft
2020-12 treats `format` as an annotation unless the validator turns on format assertion.

### Justification

One file holds all endpoints in a form that an operator can read (R1). A misspelled member stops the start instead of
being ignored, and the error shows the operator what to correct (R1, R2). A new optional member leaves existing files
valid with the same meaning, so only a removal or a new meaning raises the version (R3, R5).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Nobody can read them with 40 shops.
- **A2. Ignore a member that the format does not define.** A typo in `enabled` then goes unnoticed, and the endpoint
  keeps running. Rejected by R1.

## Consequences

Negative:

- Every shop has to serve `/ping` under its endpoint URL. An endpoint that does not pass the ping gets no events (R6,
  R7).
- An older service stops the start on a file that uses a newer optional member, although the `version` is the same. A
  rollback then needs the member removed from the file (R1, R5).
- A change to the file takes effect only at the next start (R1).
- An installation that has its endpoints in environment variables gets the outcome of R4 on upgrade.

Follow-ups:

- When this record is accepted, ADR-0001 gains a line under **Related ADRs**: ADR-0008 R7 replaces ADR-0001 R1.

## Open points

- **O1.** What does an installation without `webhooks.json` get on upgrade? The answers under consideration are that it
  stops the start, or that the service still reads the environment variables. The team decides. Affects R4.
- **O2.** When does the service send the ping again to an endpoint that has not passed it, and what happens to events
  in the meantime? They can be held and sent later, or never sent to that endpoint. The team decides. Affects R6 and R7.
- **O3.** Which responses pass the ping? It is open whether the status must be 200 or any 2xx, whether the body can have
  other members, and whether `uptime` can have a fraction. The team decides. Affects R6.
- **O4.** Does a new required member raise the `version`? The answers under consideration are yes and no. The team
  decides. Affects R5.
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

Both items are in. The new retry schedule is in ADR-0005 R2, and the endpoints file is a new `Proposed` record, ADR-0008, with its schema in `internal/config/webhooks.schema.json`. I kept the schema in its own file because an accepted record can't be edited when you add an optional member.

**Other changes caused by the new schedule**
- ADR-0006: I removed the 31-minute limit from ADR-0006 R2 and updated the Context.
- ADR-0007: I updated the Context and Justification and added an open point. Is 3 failed events still the right threshold for ADR-0007 R1?
- ADR-0002: its Context still says a webhook is retried for about half an hour. It's accepted, so I left it unchanged.

**Check this in ADR-0008**
- ADR-0008 R7 replaces ADR-0001 R1, which is accepted. The old rule sends events to every registered endpoint, which clashes with skipping endpoints that haven't passed the ping. The new rule also spells out the handling of `shop`, `events`, and `enabled`.
- I read your format as meaning that any schema violation stops the start, not only an unknown member or a wrong version.

**Questions**
1. What should an upgraded installation do when it has no `webhooks.json` (ADR-0008 R4)?
2. If an endpoint hasn't passed the ping, when is it pinged again, and are its events held or skipped? The service restarts several times a day, so this matters.
3. Which responses pass the ping: which status codes, are extra members allowed, and can `uptime` have a fraction?
4. Does a new required member raise the version?
5. Why the ping? The notes give no reason, so the record has none. It could also be a record of its own, since it may change for different reasons than the file format. Do you want it split out?

Every shop will need to add `/ping` before this ships, so someone should tell them.

## Request 2

### File: docs/adr/0008-sign-the-timestamp-and-body-with-hmac-sha256.md

````markdown
# Sign the timestamp and body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2.
  ADR-0008 R1 and ADR-0008 R3 are added.
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November 2026, somebody sent a recorded `parcel.delivered` webhook to a
shop a second time, eight days later. The signature was still valid, because it covers the request body alone.

[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines how an HMAC is computed. It strongly discourages a key
shorter than the output of the hash, which is 32 bytes for SHA-256.

### Goals

- **G1**. Sign with a hash that the auditor accepts.
- **G2**. Let a shop detect a recorded webhook that is sent again later.
- **G3**. Keep the change that shops have to make small.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256, and send the timestamp in a header.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time of the delivery attempt that
  sends it, in whole seconds since 1970-01-01T00:00:00Z.
- **R2** (`signing`). The signature in `X-Parcel-Signature` is the HMAC-SHA256 of the value of `X-Parcel-Timestamp`, a
  dot, and the request body, in lowercase hexadecimal.
- **R3** (`signing`). After the upgrade of an existing installation, no webhook carries an HMAC-SHA1 signature.

### Implementation notes

Adds no requirement. Read the clock once for each attempt, and use that value both in the header and in the HMAC input.
The HMAC input has the form `<timestamp>.<body>`.

### Justification

HMAC-SHA256 removes SHA-1 from the signature (R2, R3, G1). Because the signature covers the timestamp, nobody without
the key can give a recorded webhook a newer time (R1, R2). A shop that rejects old timestamps can therefore reject a
replay (G2).

### Alternatives considered

- **A1. Sign the timestamp, a dot, and the body with HMAC-SHA1.** Shops would have less code to change (G3), and it
  would address the replay (G2). The auditor would still reject SHA-1 (G1). Rejected by R2.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. After the upgrade, a shop that still checks HMAC-SHA1
  finds every signature invalid (R2, R3).
- The timestamp alone does not stop a replay. A shop has to compare it with its own clock and reject an old one, and a
  replay within the age that the shop allows still passes (R1).

Follow-ups:

- @shop-support tells every shop how to check the new signature and which timestamps to reject.
- The platform team handles the length of a generated key (ADR-0004 R3), which does not fit SHA-256.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs**: ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 and ADR-0008 R3 are added.

## Open points

- **O1.** Do all shops switch at the upgrade, or is there a transition period with both signatures? This draft assumes
  that all switch at once. A transition period would need a second header and would keep SHA-1 in use for that time.
  The team decides. Affects R3.
- **O2.** Which time does `X-Parcel-Timestamp` hold: that of the delivery attempt or that of the event? This draft
  assumes the attempt, so that a late retry does not look like a replay. The team decides. Affects R1.
- **O3.** What maximum age of a timestamp are shops told to accept? The team decides. It affects no rule, but
  @shop-support needs the value.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. It replaces ADR-0003 R2, and ADR-0003 itself stays unchanged until the new record is accepted.

**Questions**
1. Can all shops switch at once? As drafted, a shop that hasn't updated its check will find every signature invalid, and may lose events once delivery gives up. The alternative is a period with both signatures.
2. Should the timestamp be the time of each attempt, as I assumed, or the time of the event?
3. How old a timestamp should shops accept? Without that check on their side, the replay from November would still work.

**For the platform team**
- ADR-0004 is accepted, so changing the default key length in ADR-0004 R3 needs a new record.
- A new default alone won't lengthen existing keys, because ADR-0004 R2 keeps them across upgrades.

I added no rule for "a shop cannot fake a webhook to another shop". ADR-0003 R3 (a key per shop) and ADR-0004 R2 (keys survive an upgrade) already cover it as long as the chart generates a different key for each shop. If the platform team replaces existing keys, that change should preserve this.
