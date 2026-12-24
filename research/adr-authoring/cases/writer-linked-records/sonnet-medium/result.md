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
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt, and after that
  every 30 minutes. A delivery that has not succeeded 24 hours after the first attempt is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

## Consequences

Negative:

- An event for an endpoint that is down stays in the outbox for up to 24 hours (R2).
- A shop whose endpoint is down for more than 24 hours still loses events (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is not final until the retries of ADR-0005 R2 have
ended.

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

Some shops close and leave their endpoint registered. The service gives up on an event only after all its retries, and
does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

## Open points

- **O1.** Is 3 still the right number in R1? It was chosen when a restart of a shop's server could fail an event. With
  the retries of ADR-0005 R2, a short restart no longer does. Events created close together during a long outage can
  also fail close together. The answers are to keep 3 or to choose another number. The team decides.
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

### File: docs/adr/0008-read-endpoints-from-a-versioned-file.md

````markdown
# Read the endpoints from a versioned file and use each one once it answers a ping

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R10 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md): ADR-0007 R1 limits
  ADR-0008 R10.

## Context

The endpoints are held in environment variables, which nobody can read any more with 40 shops. An operator maintains
them by hand. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read the endpoints from a versioned file, `webhooks.json`, and use an endpoint once it answers a ping.

### Terms

- **stops the start**: the process exits before it serves a request.
- **schema**: [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json).

### Rules

#### The file

- **R1** (`config`). The service reads the endpoints at start from `webhooks.json`, which the operator edits by hand.
- **R2** (`config`). A `webhooks.json` with a `version` other than 1 stops the start.
- **R3** (`config`). A member of `webhooks.json` that the schema does not list stops the start, and the error names the
  member.
- **R4** (`config`). A `webhooks.json` that fails validation against the schema for a reason other than those in R2 and
  R3 also stops the start.
- **R5** (`config`). When `webhooks.json` is missing at start, the service `<behavior without the file>`.

#### Versions of the format

- **R6** (`config`). Adding an optional member to the schema does not raise `version`.
- **R7** (`config`). Removing a member from the schema, or giving a member another meaning, raises `version`.

#### Use of the endpoints

- **R8** (`delivery`). Before the service uses an endpoint from `webhooks.json`, it sends `GET <url>/ping`. It uses the
  endpoint only once the endpoint answers `{"status":"ok","uptime":<seconds>}`.
- **R9** (`delivery`). The service repeats the ping of R8 every `<ping interval>` until the endpoint gives the answer
  that R8 requires.
- **R10** (`delivery`). The service sends each event of a parcel to every endpoint in `webhooks.json` whose `events`
  lists that event. It sends nothing to an endpoint whose `enabled` is `false` or that has not yet answered as R8
  requires. While ADR-0007 R1 binds the change, it also sends nothing to an endpoint that ADR-0007 R1 has switched off.

### Justification

An operator who mistypes a member learns of it at the next start, instead of running with a setting that has no effect
(R3).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Nobody can read them with 40 shops.
- **A2. Ignore a member that the format does not know.** A typo in `enabled` then leaves an endpoint running. Rejected by
  R3.

## Consequences

Negative:

- Every shop has to provide `/ping` before its endpoint receives events, including the shops that receive them today
  (R8, R10).
- One invalid entry stops the start, and with it the deliveries to all shops (R3, R4).
- A rollback to a release that does not know a new optional member stops the start if the file uses that member, although
  `version` is unchanged (R3, R6).

## Open points

- **O1.** What does an installation with endpoints in environment variables get on upgrade, when it has no
  `webhooks.json`? The answers are that the missing file stops the start, or that the service reads the variables for a
  transition period. The team decides. Affects R1 and R5.
- **O2.** How often does the service repeat the ping? The team decides `<ping interval>`. Affects R9.
- **O3.** What happens to an event created before an endpoint has answered the ping? The answers are that the endpoint
  never receives it, or that the event stays in the outbox until the endpoint answers or the delivery is marked as
  failed. The team decides. Affects R8 and R10.
````

### Message to the user

Both items are in: ADR-0005 R2 is changed in place, and the file format is the new `Proposed` ADR-0008, with your schema in `internal/config/webhooks.schema.json`.

**Other records affected by the longer retries**
- I removed the old half-hour and 31-minute figures from ADR-0006 and ADR-0007, including ADR-0006 R2.
- ADR-0007 R1's threshold of 3 rested on the short retry window. I replaced that justification with an open point. Do you want to keep 3?
- The Context of ADR-0002 still says "about half an hour". It is accepted, so I left it. None of its rules change.

**ADR-0008 goes beyond your notes**
- **It replaces an accepted rule.** Holding back events until a ping succeeds contradicts ADR-0001 R1, so ADR-0008 R10 replaces it. ADR-0001 gets its back-link only when ADR-0008 is accepted.
- **Switched-off endpoints:** ADR-0008 R10 gives way to ADR-0007 R1.
- **Other invalid files:** I assumed that any other schema violation also stops the start (ADR-0008 R4).

**Before you roll this out:** every shop needs `/ping`, or its endpoint receives nothing.

**Questions that block acceptance of ADR-0008**
1. Without `webhooks.json`, should an upgraded installation fail to start, or read the environment variables for a while?
2. How often should the service repeat an unanswered ping?
3. Should events created before the ping succeeds be kept or dropped?

The ping could also be its own record, since it could change for different reasons than the file format. I kept it in ADR-0008, as your notes did. Should I split it out?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp.md

````markdown
# Sign each webhook and its timestamp with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2,
  and ADR-0008 R1 adds a requirement.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1.

In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days later. The
signature was still valid, because it covers the request body alone.

## Decision

We will sign the timestamp of each webhook together with its body, using HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time of the attempt that sends it, in
  seconds since 1970.
- **R2** (`signing`). The signature in `X-Parcel-Signature` is the
  [HMAC](https://www.rfc-editor.org/rfc/rfc2104)-SHA256 of the value of `X-Parcel-Timestamp`, a dot, and the request
  body, in lowercase hexadecimal.

### Implementation notes

Adds no requirement. Compute the signature over the exact bytes of the body that the service sends.

### Justification

SHA-256 addresses the auditor's objection, and the signed timestamp lets a shop detect an old webhook that is sent again
(R1, R2).

### Alternatives considered

- **A1. Add the timestamp and keep SHA-1.** Shops would have less to change, and it would address the repeated webhook,
  but the auditor would still not accept the signature. Rejected by R2.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not done so cannot verify any webhook
  sent after the upgrade (R2).
- A webhook that is sent again still has a valid signature. A shop detects it only if its code also rejects an old
  timestamp.

Follow-ups:

- @shop-support tells every shop how to check the new signature.
- The platform team changes the length of the generated keys for HMAC-SHA256, in a record that replaces ADR-0004 R3.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs**: ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds a requirement.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` carry on a retry? R1 assumes the time of each attempt, so that a shop can
  reject old timestamps and still accept a late retry. The other answer is the time of the first attempt. The team
  decides. Affects R1 and R2.
- **O2.** Do all shops switch at the upgrade? R2 assumes that they do. The other answer is a transition period in which
  the service also sends the SHA-1 signature, for example in a second header. The team decides, with @shop-support and
  with regard to the auditor. Affects R2.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0003 stays unchanged until ADR-0008 is accepted.

**Replay protection depends on the shops.** The new signature alone does not stop a repeated webhook. Each shop also has to reject old timestamps. I suggest that @shop-support tells shops to do this and recommends a maximum age; your notes give none.

**Left out of the rules:** "a shop cannot fake a webhook to another shop, also after an upgrade" is already covered by ADR-0003 R3 and ADR-0004 R2.

**For the platform team:** RFC 2104 strongly discourages keys shorter than the hash output, which is 32 bytes for SHA-256. ADR-0004 R3 generates 20 bytes by default. ADR-0004 R2 keeps existing keys on upgrade, so a longer default alone does not lengthen them.

**Questions that block acceptance**
1. Should each retry get a fresh timestamp, as I assumed?
2. Should all shops switch at the upgrade, or do you want a period with both signatures? With an immediate switch, a shop that is not ready cannot verify any webhook.
