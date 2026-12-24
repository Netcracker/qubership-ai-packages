## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down, for a moment or for a whole night.
In December 2026, the server of one shop was down for a night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every 30
  minutes. When the delivery has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

Retrying for 24 hours covers an endpoint that is down for a whole night (R2).

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before, then mark the delivery as failed.** Rejected by R2.
  This was the earlier answer of this record. It gives up 31 minutes after the first attempt, so a shop whose server is
  down for a night loses events.

## Consequences

Negative:

- After an outage of a few minutes, an event can arrive up to 30 minutes after the endpoint is back (R2). In return, an
  outage of a night loses no event.
- The outbox table holds the events for an endpoint that is down for up to 24 hours (R2).
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. For a delivery that keeps failing, the answer is final only
when the retry period of ADR-0005 R2 has ended.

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

Some shops close and leave their endpoint registered. The service retries an event for such a shop for the whole retry
period of ADR-0005 R2, and does so again for every new event.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An endpoint that fails three events in a row has accepted none of them for the whole retry period of ADR-0005 R2, which
is far longer than a restart of the shop's server takes (R1).

## Open points

- **O1.** Does R1 still need 3 events? The number was chosen when the service gave up on an event after about half an
  hour, so that a single failed event could be a restart of the shop's server. With the retry period of ADR-0005 R2, a
  restart no longer makes an event fail. The answers are to keep 3 events, or to switch off the endpoint at the first
  event that is marked as failed. The maintainers of the service decide. Affects R1.
````

### File: docs/adr/0008-read-endpoints-from-webhooks-json.md

````markdown
# Read the endpoints from `webhooks.json`, a file with a versioned format

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

The endpoints are in environment variables. With 40 shops, nobody can read them any more. Operators edit the endpoints by
hand, and a typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read the endpoints at start from `webhooks.json`, which the operator edits by hand. The file has a versioned
format, and a file that does not follow the format stops the start.

### Terms

- **stops the start**: the process exits with an error before it sends a webhook. A parser meets a rule with this
  outcome by returning an error.
- **the schema**: the JSON Schema in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json).

### Rules

#### Reading the file

- **R1** (`config`). At start, the service reads the endpoints from `webhooks.json` and from no environment variable. A
  missing `webhooks.json` stops the start, and the error names the file.
- **R2** (`config`). The schema defines the format of `webhooks.json`. A required member that is missing, or a value
  that the schema does not allow, stops the start, and the error names the member.
- **R3** (`config`). The member `version` of `webhooks.json` is a whole number. The service reads version 1, and any
  other version stops the start.
- **R4** (`config`). A member that the schema does not define, in any object of `webhooks.json`, stops the start, and the
  error names the member.

#### Meaning of an entry

- **R5** (`config`). An entry in `endpoints` registers its `url`, in the sense of ADR-0001 R1, for the events of its
  `shop` whose type is in its `events`. An entry whose `enabled` is `false` registers its `url` for no event.

#### Changing the format

- **R6** (`config`). A change that removes a member from the schema or gives a member another meaning raises the version.
  A change that adds an optional member keeps the version.

### Implementation notes

Adds no requirement. Validate the file against the schema before decoding it. `DisallowUnknownFields` of Go's
`encoding/json` is not enough for R4, because that package also matches member names that differ only in case, so it
accepts `Enabled` for `enabled`.

To migrate an installation, write its endpoints from the environment variables into `webhooks.json` before the upgrade.

### Justification

An operator can read and review 40 shops in one file (R1). The operator edits the file by hand, so typos are expected.
An error at start shows a typo at once and names the place to fix (R2, R4).

The version lets the service reject a file whose members it would misread (R3, R6). The schema is a file of its own, so
that adding an optional member takes one pull request and no new record (R2, R6).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Rejected by R1: nobody can read them with 40 shops.
- **A2. Ignore a member that the format does not know.** Rejected by R4: a typo in `enabled` then leaves the endpoint
  running, and nobody notices.

## Consequences

Negative:

- An installation that is upgraded without a `webhooks.json` does not get past the start (R1). In return, no
  installation runs without its endpoints unnoticed.
- One typo in the entry of one shop stops the service for all shops (R2, R4). In return, the typo is found at once.
- A release that does not know a new optional member rejects a file that uses it, although the version is the same (R4,
  R6). Before a rollback to such a release, the operator has to remove the member from the file.

## Open points

- **O1.** Do a missing `webhooks.json`, a missing required member, and a value that the schema does not allow stop the
  start? R1 and R2 assume that they do. The other answer is to log an error and run without the endpoints concerned. The
  maintainers of the service decide. Affects R1 and R2.
- **O2.** Does a new required member raise the version? The answers are yes, because files that were valid stop the
  start, or no. The maintainers of the service decide. Affects R6.
- **O3.** Can a shop switch on an endpoint in the console, as ADR-0007 R2 describes, while its `enabled` is `false`? R5
  assumes that `false` wins. The other answer is that the console wins. The maintainers of the service decide. Affects
  R5 and ADR-0007 R2.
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

The new retry schedule is in ADR-0005 R2, and the new record for the endpoint file is ADR-0008. I left the ping out of ADR-0008, because it is a decision of its own.

**Retry schedule**

ADR-0005 is still `Proposed`, so I changed it in place. I also added the reason and the costs. Two other `Proposed` records relied on the old half hour, so I edited them too:

- **ADR-0006:** the context and ADR-0006 R2 no longer give 31 minutes. A delivery shows `retrying` until it succeeds or is marked as failed.
- **ADR-0007:** I corrected the context and the justification. ADR-0007 R1 is unchanged, but its reason for waiting for 3 events was that one failed event could be a server restart. That no longer holds with 24 hours of retries.

ADR-0002 also mentions "about half an hour" in its context. It is accepted, so it stays as it is, and its rules still hold.

**Endpoint file**

- The schema is in `internal/config/webhooks.schema.json`, exactly as you gave it, and ADR-0008 links to it. An accepted record is final, so with the schema inside it, each new optional member would need a new record.
- Your notes do not say what `shop`, `events`, and `enabled` do. I wrote the meaning their names suggest in ADR-0008 R5, so please check it.

**Ping before first use**

This rule is about when the service may send to an endpoint, not about the file. I propose a separate record, "Send events to an endpoint only after it has answered a ping". It would say that the service sends `GET <url>/ping` and uses the endpoint once it answers `{"status":"ok","uptime":<seconds>}`.

It may conflict with the accepted ADR-0001 R1, on which endpoints get an event. If events from before the first good answer are dropped, the new record has to replace that rule.

**Questions**

1. Should I write the ping record? If so:
   - Do events from before the first good answer wait, or are they dropped?
   - How often is the ping repeated, and what is its timeout?
   - Does the service use `uptime` for anything?
2. Should an endpoint still be switched off after 3 failed events, or after the first one (ADR-0007 O1)?
3. Should a missing file, a missing required member, or an invalid value such as an `http://` URL stop the start? I assumed yes (ADR-0008 O1).
4. Does a new required member raise the version (ADR-0008 O2)?
5. If `enabled` is `false`, can a shop still switch the endpoint on in the console? I assumed no (ADR-0008 O3).

ADR-0007 and ADR-0008 cannot be accepted until their open points are settled.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds the header `X-Parcel-Timestamp`.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)

## Context

The auditor of a shop no longer accepts SHA-1, the hash in the signature of ADR-0003 R2.

In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
first. The signature was still right, because it covers the body alone, and nothing in the webhook showed its age.

## Decision

We will sign the timestamp and the body of each webhook with HMAC-SHA256, and send the timestamp in a header.

### Terms

- **HMAC-SHA256**: the HMAC that RFC 2104, <https://www.rfc-editor.org/rfc/rfc2104>, defines, with SHA-256 as its hash
  function.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time of the delivery attempt, in whole
  seconds since 1970-01-01T00:00:00Z.
- **R2** (`signing`). The signature of a webhook is the HMAC-SHA256 of the value of its `X-Parcel-Timestamp` header, a dot
  (`.`), and the request body, joined in this order, in lowercase hexadecimal.

### Justification

SHA-256 replaces the hash that the auditor rejects (R2). The timestamp shows a shop how old a webhook is (R1). The
signature covers the timestamp, so nobody without the key can give a recorded webhook a new one (R2).

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Rejected by R2. Shops would change less, and a shop could recognize
  a recorded webhook, but the auditor would still reject the signature.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not done so when the service changes the
  signature rejects every webhook (R2). In return, the signature passes the audit and covers the timestamp.
- A recorded webhook still has a right signature. A shop stops it only by also rejecting a timestamp that is too old
  (R1), and a copy sent before that age still passes.

Follow-ups:

- @shop-support tells the shops how to check the new signature and the age of the timestamp.
- The platform team settles the key length of ADR-0004 R3 for HMAC-SHA256 in a record of its own. RFC 2104 discourages
  keys shorter than the output of the hash, which is 32 bytes for SHA-256. That record also has to cover the keys that
  exist, because of what ADR-0004 R2 settles for them on an upgrade.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs** that says that ADR-0008 R2 replaces
  ADR-0003 R2 and that ADR-0008 R1 adds the header `X-Parcel-Timestamp`.

## Open points

- **O1.** Is the timestamp the time of the delivery attempt or the time of the event? R1 assumes the attempt, so that a
  late retry does not look like a recorded webhook. With the time of the event, a shop would have to accept timestamps
  as old as the latest retry. The maintainers of the service decide. Affects R1.
- **O2.** Do all shops get the new signature at once? R2 assumes that they do. The other answer is a transition, in
  which a shop gets the old signature until it has changed its code. The maintainers of the service decide with
  @shop-support. Affects R2.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. It replaces ADR-0003 R2 and adds the `X-Parcel-Timestamp` header. ADR-0003 is accepted, so its R2 applies until ADR-0008 is accepted. I left the ADR-0003 file unchanged: its link to ADR-0008 is added on acceptance.

**The new signature does not stop a replay on its own.** A webhook sent again eight days later still has a right signature. The shop also has to reject timestamps that are too old, so @shop-support needs to tell shops about both checks.

**What I left out of the rules**

- **Faking a webhook to another shop:** accepted rules already cover this. ADR-0003 R3 is about whose key signs a webhook, and ADR-0004 R2 is about what an upgrade does to existing keys. ADR-0008 changes neither.
- **Key length:** this is a follow-up for the platform team. ADR-0004 is accepted, so changing the length in ADR-0004 R3 takes a new record. A new default would reach only new keys, because ADR-0004 R2 keeps the existing 20-byte ones. The platform team needs to decide what happens to those as well.

**Questions**

1. Is the timestamp the time of the delivery attempt or of the event? I assumed the attempt, so that a late retry does not look like a replay (ADR-0008 O1).
2. Do all shops switch at once, or is there a transition? I assumed at once, which means that a shop with the old check rejects every webhook from that moment (ADR-0008 O2).
3. What maximum age should @shop-support recommend to the shops? The record gives no number, because the check runs in the shops' code.

The first two questions have to be settled before ADR-0008 can be accepted.
