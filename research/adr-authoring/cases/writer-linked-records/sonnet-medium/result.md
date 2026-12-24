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
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt, and after that 30
  minutes after the attempt before it. When the delivery has not succeeded 24 hours after the first attempt, it is marked
  as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes apart and then give up.** This earlier schedule ends 31 minutes after the first
  attempt, so a longer outage loses events (R2).

## Consequences

Negative:

- A shop that misses the first attempt because of a short outage gets the event at least 5 minutes late (R2).
- A delivery to an endpoint that stays down remains in the outbox for 24 hours, so the table grows during a long outage
  (R2).
- An outage longer than 24 hours still ends in failed deliveries (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is not final while the retries of ADR-0005 R2 run.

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
ADR-0005 R2 end, and does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An endpoint that fails three events in a row has been away for at least as long as the retries of ADR-0005 R2 last for
one event (R1).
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

### File: docs/adr/0008-configure-endpoints-in-webhooks-json.md

````markdown
# Configure in `webhooks.json` which endpoints receive which events

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R7 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are in environment variables, which nobody can read any more with 40 shops. An operator edits the endpoints
by hand. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will configure in a versioned file, `webhooks.json`, which endpoints receive which events, and use an endpoint only
once it answers a ping.

### Terms

- **stops the start**: the process exits before it serves a request or sends a webhook. A parser meets this by returning
  an error.
- **schema**: the JSON Schema in [`webhooks.schema.json`](../../internal/config/webhooks.schema.json).

### Rules

#### File

- **R1** (`config`). The service reads the endpoints at start from `webhooks.json` and from no other source. A missing or
  unreadable `webhooks.json` stops the start.
- **R2** (`config`). A member of `webhooks.json` that the schema does not define stops the start, and the error names the
  member.
- **R3** (`config`). The service reads only the `version` that the schema sets, a whole number that starts at 1. Any
  other `version` in `webhooks.json` stops the start.
- **R4** (`config`). A `webhooks.json` that is not valid JSON or does not validate against the schema stops the start.

#### Versions

- **R5** (`config`). A change to the schema that removes a member, gives a member another meaning, or adds a required
  member raises `version`. A change that only adds an optional member keeps `version`.

#### Endpoints

- **R6** (`delivery`). Before the service uses an endpoint of `webhooks.json`, it sends `GET <url>/ping`. It uses the
  endpoint only once the endpoint answers `{"status":"ok","uptime":<seconds>}`.
- **R7** (`delivery`). The service sends each event of a parcel to every endpoint of `webhooks.json` that lists the
  event's type in `events`, has `enabled` true or absent, and has answered the ping of R6, and to no other endpoint. An
  endpoint that is switched off under ADR-0007 R1 gets no event. This exception holds only while ADR-0007 R1 binds the
  change.

### Implementation notes

Adds no requirement. Embed the schema in the binary with `go:embed` and validate the file with a library that supports
JSON Schema draft 2020-12. Move each endpoint from the environment variables into `webhooks.json`.

### Justification

Rejecting an unknown member makes a typo such as the one in `enabled` visible at the next start (R2).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Nobody can read them with 40 shops (R1).

## Consequences

Negative:

- A shop whose endpoint does not answer the ping gets no events, including a shop that receives them today (R6, R7).
- A mistake in the entry of one shop stops the start of the service for every shop (R2, R4).
- A release that predates a new optional member stops at a file that uses the member, although `version` is the same
  (R2, R5). This matters for a rollback.

Follow-ups:

- Tell every shop to serve `/ping` before the service starts to require it.
- When this record is accepted, add to ADR-0001 under **Related ADRs** that ADR-0008 R7 replaces ADR-0001 R1.

## Open points

- **O1.** Do the environment variables still work after the upgrade, and what does a missing file do? Assumed: the
  variables are no longer read, and a missing file stops the start. The alternative is to fall back to the variables for
  a transition period. The team decides. Affects R1.
- **O2.** Does any schema violation stop the start, such as a `url` without `https://` in one entry? Assumed: yes. The
  alternative is to skip that endpoint and report it. The team decides. Affects R4.
- **O3.** When is a failed ping repeated, and what happens to the events that arise in the meantime? The events can be
  held in the outbox until the endpoint answers, or not be delivered to it at all. The team decides. Affects R6 and R7.
- **O4.** Does a new required member raise `version`? Assumed: yes, because an existing file would no longer be valid.
  The alternative is to keep `version`. The team decides. Affects R5.
````

### Message to the user

I changed ADR-0005 R2, added ADR-0008 as `Proposed`, and put your format into `internal/config/webhooks.schema.json`, which the new record cites.

**Check these before merging**

- **Shops without `/ping` get nothing.** From the release that enforces ADR-0008 R6, every existing shop has to serve it first. Events from the meantime may be lost, depending on ADR-0008 O3.
- **ADR-0001 R1 is replaced.** It is accepted and says every registered endpoint gets each event. `events`, `enabled`, and the ping narrow that, so ADR-0008 R7 replaces it. ADR-0001 itself stays unchanged until ADR-0008 is accepted.
- **ADR-0007 lost part of its reasoning.** A server restart can no longer plausibly fail an event, so I removed that sentence. A dead endpoint is now switched off no sooner than 24 hours after an attempt. Do you still want the threshold to be 3 events?

**Other edits and notes**

- I removed the 31-minute and half-hour figures from ADR-0006 and ADR-0007.
- ADR-0002's Context still says a failed webhook is retried for about half an hour. It is accepted, so I left it. Its rules still work with the new schedule.
- I read "then every 30 minutes" as 30 minutes after the previous attempt.
- The schema rejects a `$schema` member inside `webhooks.json` itself. If operators want editor completion that way, add it as an optional property.

**Questions** (ADR-0008 cannot be accepted until these are settled)

1. O1: Should the environment variables keep working for a while, and should a missing file stop the start?
2. O2: Should one invalid entry stop the whole service, or only disable that endpoint?
3. O3: How often is a failed ping repeated, and are events held until it succeeds?
4. O4: Does a new required member raise `version`?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-hmac-sha256-and-a-timestamp.md

````markdown
# Sign each webhook with HMAC-SHA256 over its timestamp and body

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2,
  and ADR-0008 R1 adds a requirement.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

The signature of ADR-0003 R2 uses SHA-1 and covers the request body alone. A shop's auditor no longer accepts SHA-1. In
November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days later, and its
signature was still right.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time the attempt is sent, in seconds
  since 1970-01-01T00:00:00Z.
- **R2** (`signing`). The signature in `X-Parcel-Signature` is the HMAC-SHA256
  ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)), under the shop's signing key, of the value of
  `X-Parcel-Timestamp`, a dot, and the request body, in lowercase hexadecimal.

### Implementation notes

Adds no requirement. Sign the same bytes that are sent. For the timestamp `1798070400` and the body `{"id":7}`, the HMAC
input is `1798070400.{"id":7}`.

### Justification

Because the signature covers the timestamp, nobody without the key can give a recorded webhook a newer time (R2).

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have less to change, and a shop could still detect an
  old webhook. The auditor's objection to SHA-1 would remain. R2 rules this out.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not changed it sees a wrong signature on
  each webhook (R2).
- A replayed webhook still has a right signature. A shop detects the replay only if it also checks the age of
  `X-Parcel-Timestamp` (R1, R2).

Follow-ups:

- @shop-support tells every shop how to check the new signature and the age of the timestamp.
- The platform team changes the length of the generated keys. The length in ADR-0004 R3 is below the output length of
  SHA-256, and RFC 2104 section 3 strongly discourages such keys. ADR-0004 is accepted, so the change takes a new record.
- When this record is accepted, add to ADR-0003 under **Related ADRs** that ADR-0008 R2 replaces ADR-0003 R2 and that
  ADR-0008 R1 adds a requirement.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` hold on a retried delivery? Assumed: the time of that attempt. The
  alternative is the time of the first attempt, and then an age check by the shop could reject late retries. The team
  decides. Affects R1.
- **O2.** How do shops move to the new signature? Assumed: the service changes over at once. The alternative is to send
  the old and the new signature side by side for a period. The team and @shop-support decide. Affects R2.
- **O3.** What maximum age of a timestamp are shops told to accept? The team and @shop-support decide. It affects no
  rule, but without an age check a replay is still accepted.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. It replaces ADR-0003 R2 and adds the timestamp header.

**Check these before accepting**

- **The timestamp alone does not stop a replay.** A recorded webhook keeps a right signature. Each shop has to reject timestamps that are too old, so @shop-support needs to tell them that too.
- **An immediate switch can lose events.** A shop that has not updated its check will probably reject every webhook, and a delivery that keeps failing is eventually given up (ADR-0008 O2).
- **Keys:** the platform team should also decide what happens to existing keys, which ADR-0004 R2 keeps through an upgrade.

I did not add a rule that one shop cannot fake a webhook to another. ADR-0003 R3 and ADR-0004 R2 already cover what your note asks for.

**Questions** (the record cannot be accepted until these are settled)

1. O1: Should a retry carry the time of that attempt, as I assumed, or of the first one?
2. O2: Do all shops switch at once, or do you want a period with both signatures? A second signature would need its own rule, for example in a new header.
3. O3: What maximum age should shops accept?
