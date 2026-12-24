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
December 2026 a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every 30
  minutes. When it has not succeeded 24 hours after the first attempt, the delivery is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before, and give up after the last retry.** This was the
  earlier answer. It gives up 31 minutes after the first attempt, so a shop that is down for a night loses its events.
  Rejected by R2.

## Consequences

Negative:

- The outbox table grows while a shop's server is down, because the deletion of a row under ADR-0002 R2 waits until the
  longer retries end (R2). In return, a shop still gets its events after an outage of one night.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is final once the delivery has succeeded or is
marked as failed under ADR-0005 R2.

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

An endpoint that fails three events in a row has been away for at least as long as ADR-0005 R2 keeps trying one event
(R1).

## Open points

- **O1.** Is 3 still the right count in R1? The retries of ADR-0005 R2 outlast a restart of the shop's server, so a
  restart is no longer a reason to wait for more than one failed event. The answers are to keep 3 or to switch the
  endpoint off at the first failed event. The approvers of this record decide.
````

### File: docs/adr/0008-read-endpoints-from-a-file.md

````markdown
# Read the endpoints from `webhooks.json` and ping each one before use

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R7 replaces ADR-0001 R1.
- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are in environment variables. With 40 shops, nobody can read them any more. An operator maintains the
endpoints by hand, so typos happen: a typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read the endpoints from a versioned file, `webhooks.json`, that the operator edits by hand, and use an endpoint
only once it has answered a ping.

### Terms

- **stops the start**: the process exits with an error before it sends a webhook or a ping. The code that reads the file
  meets this by returning an error.
- **the schema**: the JSON Schema in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json), which defines the members of
  `webhooks.json` and their values.

### Rules

#### File

- **R1** (`config`). The service reads the endpoints at start from `webhooks.json` and from no other source. A missing
  `webhooks.json` stops the start, and the error names the file.
- **R2** (`config`). A `webhooks.json` that is not valid against the schema stops the start, and the error names the
  member at fault. R3 and R4 decide the cases of the version and of an unknown member.
- **R3** (`config`). The service reads version 1 of the format. A `webhooks.json` whose `version` is missing or is not 1
  stops the start.
- **R4** (`config`). A member of `webhooks.json` that the schema does not define, at the top level or in an endpoint,
  stops the start, and the error names the member.

#### Changes to the format

- **R5** (`config`). A change to the schema that adds an optional member keeps the `version`. A change that removes a
  member or gives it another meaning raises the `version` by a whole number.

#### Use of an endpoint

- **R6** (`delivery`). Before the service uses an endpoint from `webhooks.json`, it sends `GET <url>/ping`, where
  `<url>` is the `url` of the endpoint. The endpoint has answered the ping once it returns
  `{"status":"ok","uptime":<seconds>}`, where `<seconds>` is a number.
- **R7** (`delivery`). The service sends each event of a parcel to every endpoint in `webhooks.json` whose `shop` is the
  shop of the parcel, whose `events` lists the event, whose `enabled` is not `false`, and that has answered the ping of
  R6. An endpoint that is switched off under ADR-0007 R1 gets no event; this exception holds only while ADR-0007 R1
  binds.

### Implementation notes

Adds no requirement. Check `version` before the rest of the file, so that a file of a later version is reported by its
version and not by its first unknown member. Many JSON Schema validators ignore `format` by default; turn the check on
so that `url` is checked as a URI. To migrate an installation, write its endpoints from the environment variables to
`webhooks.json` before the upgrade.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This was the earlier answer. It became unreadable as the number
  of shops grew. Rejected by R1.

## Consequences

Negative:

- An installation that still has its endpoints only in environment variables does not start after the upgrade (R1).
- A release that does not know a new optional member stops the start on a file that uses it, although the `version` is
  the same (R4, R5). An operator who goes back to an older release has to remove the member first. In return, a typo is
  found at the start.
- Each shop has to serve `/ping` under the URL of its endpoint, or it gets no events (R6, R7).

Follow-ups:

- Once this record is accepted, add to **Related ADRs** of ADR-0001 that ADR-0008 R7 replaces ADR-0001 R1.

## Open points

- **O1.** When does the service send the ping again? The notes give no interval for an endpoint that does not answer,
  no time limit for the answer, and do not say whether an endpoint that has answered is pinged again after the next
  start. The approvers of this record decide. Affects R6.
- **O2.** What happens to an event while its endpoint has not answered the ping? Either the event waits in the outbox
  table and is sent after the answer, or it is not sent to that endpoint at all. The service restarts several times a
  day, so with the second answer and a new ping after each start, a shop that is down during a restart loses events
  that the retries of ADR-0005 R2 are meant to save. The approvers of this record decide. Affects R7.
- **O3.** Does every fault in the file stop the start? R1 and R2 assume so for a missing file and for an invalid value,
  such as a `url` without `https://`. The other answer for an invalid value is to skip the endpoint and report it. The
  approvers of this record decide. Affects R1 and R2.
- **O4.** Does a new required member raise the `version`? Either it does, because existing files become invalid, or it
  does not. The approvers of this record decide. Affects R5.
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

Both changes are in the records: the new retry schedule is in ADR-0005 R2, and the endpoint file has a new record, ADR-0008. All the records I touched are `Proposed`, so none of this binds a change yet.

**Retry schedule**

- **ADR-0005:** I changed ADR-0005 R2 in place, and added the lost night to the context and the old schedule as a rejected alternative. The new schedule makes the outbox table grow during an outage, and the record lists that as a cost.
- **ADR-0006:** The context and ADR-0006 R2 said 31 minutes. They now refer to ADR-0005 R2 instead.
- **ADR-0007:** I removed the "half hour" from the context and the justification. ADR-0007 R1 is unchanged.
- **ADR-0002:** I left this one alone because it is accepted. Its context still says a webhook is retried for "about half an hour", which needs an editorial fix once ADR-0005 is accepted. Its rules still hold.

**Endpoint file**

- **Schema:** Your schema is unchanged in `internal/config/webhooks.schema.json`, and the record links to it. A new optional member then needs only a change to that file, not a new record.
- **Replaced rule:** ADR-0001 R1 sends every event to every registered endpoint. That conflicts with `enabled`, and with holding back an endpoint until it answers the ping. ADR-0008 R7 therefore replaces it and says which endpoints get an event. I took the meaning of `shop`, `events`, and `enabled` from their names, so please check that rule. ADR-0001 gets its link back when ADR-0008 is accepted.

**Questions**

1. Has the team accepted ADR-0005 with the new schedule? If so, on which date?
2. Should an endpoint still be switched off only after 3 failed events (ADR-0007 O1)? The reason for waiting was that a server restart could fail one event, and 24 hours of retries now cover that.
3. How often is the ping repeated, how long does the service wait for an answer, and is each endpoint pinged again after every restart (ADR-0008 O1)?
4. Do events wait while an endpoint has not answered the ping, or are they dropped (ADR-0008 O2)? If they are dropped, a shop that is down while the service restarts could lose events again.
5. Should a missing file or an invalid value also stop the start (ADR-0008 O3)? I assumed yes.
6. Does a new required member raise the version (ADR-0008 O4)? Your notes cover only optional ones.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds the timestamp header.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

The signature is an HMAC-SHA1 of the request body. Two things are wrong with it:

- A shop's auditor no longer accepts SHA-1.
- In November 2026 somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
  first. The signature was still right, because it covers the body alone.

## Decision

We will send a timestamp with each webhook and sign the timestamp and the request body with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which the service sends it,
  in whole seconds since 1970-01-01 00:00:00 UTC. A retry carries the time of the retry.
- **R2** (`signing`). The signature is the HMAC-SHA256 ([RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)) of the value
  of `X-Parcel-Timestamp`, a dot (`.`), and the request body, in this order, in lowercase hexadecimal.

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have less to change. It lets a shop detect a webhook
  that is sent again, but the auditor would still reject the signature. Rejected by R2.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that still checks the old signature rejects every
  webhook after the upgrade (R2).
- A recorded webhook keeps a valid signature. Only a shop that also rejects an old `X-Parcel-Timestamp` is protected
  from a webhook that is sent again (R1, R2).

Follow-ups:

- @shop-support tells every shop to change its signature check and to reject a webhook with an old timestamp.
- The platform team replaces the key length of ADR-0004 R3 with one that fits HMAC-SHA256, and decides what happens to
  the keys that exist, which ADR-0004 R2 covers.
- Once this record is accepted, add to **Related ADRs** of ADR-0003 that ADR-0008 R2 replaces ADR-0003 R2 and that
  ADR-0008 R1 adds the timestamp header.

## Open points

- **O1.** Which time does the timestamp of a retry hold? R1 assumes the time of the retry, so that a shop can reject old
  timestamps after a short time and still accept a late retry. The other answer is the time of the first attempt, and a
  shop then has to accept timestamps as old as the last retry. The approvers of this record decide. Affects R1 and R2.
- **O2.** How do the shops move to the new signature? R2 assumes that it changes for all shops at once with the upgrade.
  The other answer is to switch each shop once it has changed its check. The approvers of this record decide. Affects
  R1 and R2.
````

### Message to the user

I wrote the decision up as ADR-0008, with status `Proposed`. ADR-0008 R2 replaces ADR-0003 R2, and ADR-0008 R1 adds the `X-Parcel-Timestamp` header. ADR-0003 is accepted, so it stays as it is and gets a link back once ADR-0008 is accepted. Until then, ADR-0003 R2 still applies.

**The new signature does not stop a repeated webhook by itself.** A recorded webhook still has a valid signature for its old timestamp, so each shop also has to reject old timestamps. I added that to what @shop-support tells the shops.

**Left out of the record:** the point that a shop cannot fake a webhook to another shop, also after a chart upgrade. ADR-0003 R3 and ADR-0004 R2 already cover it, and this change does not touch them.

**For the platform team:** the key length is ADR-0004 R3, in an accepted record, so changing it takes a new record. A new length alone does not reach shops that already have a key, because ADR-0004 R2 keeps existing keys on upgrade. The team also has to decide whether to replace those keys. If it does, ADR-0004 R2 needs a replacement too.

**Questions**

1. Does a retry carry its own sending time, or the time of the first attempt (ADR-0008 O1)? I assumed its own time, which lets shops use a short age limit.
2. Do all shops switch at once, or each shop when it is ready (ADR-0008 O2)? I assumed all at once, which means a shop that has not changed its check by then rejects every webhook.
3. What maximum timestamp age should @shop-support recommend to the shops?

The first two questions block acceptance of the record. The third does not.
