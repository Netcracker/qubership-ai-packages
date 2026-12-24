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
  minutes. When the delivery has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry five times, 1, 2, 4, 8, and 16 minutes after the attempt before.** This was the earlier answer of this
  record, and R2 rules it out. The last retry came 31 minutes after the first attempt, too early for a server that is
  down for a night.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is final when the retries of ADR-0005 R2 have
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

An endpoint that fails three events in a row has been away for at least the whole retry time of ADR-0005 R2, which is
far longer than a restart of the shop's server takes (R1).

## Open points

- **O1.** Does R1 still need 3 events? One event marked as failed already shows that the endpoint was away for the whole
  retry time of ADR-0005 R2. The answers are to keep 3 or to switch off after 1. The approvers of this record decide.
````

### File: docs/adr/0008-read-endpoints-from-a-file.md

````markdown
# Read the endpoints from `webhooks.json` and ping each one before use

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

The service sends webhooks to the endpoints of 40 shops, and operators maintain the list by hand. A typo in `enabled`
once kept an endpoint running for a week.

## Decision

We will read the endpoints from a versioned file, `webhooks.json`, and use an endpoint only after it has answered a ping.

### Terms

- **stops the start**: the process exits with an error before it sends a ping or a webhook.

### Rules

#### The file

- **R1** (`config`). The service reads the endpoints at start from `webhooks.json` and from no other source.
- **R2** (`config`). The JSON Schema [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json)
  defines the format of `webhooks.json`. A `webhooks.json` that is missing or does not match the schema stops the start.
- **R3** (`config`). A member of `webhooks.json` that the schema does not define stops the start, and the error names the
  member.

#### The version

- **R4** (`config`). The member `version` of `webhooks.json` is a whole number. The service reads version 1, and any
  other version stops the start.
- **R5** (`config`). A change to the format that adds an optional member keeps the version. A change that removes a
  member or gives it another meaning raises the version.

#### The ping

- **R6** (`delivery`). After each start, the service sends `GET <url>/ping` to an endpoint from `webhooks.json`, where
  `<url>` is the endpoint's `url`. The service sends no webhook to the endpoint until the endpoint has answered with
  `{"status":"ok","uptime":<seconds>}`, where `<seconds>` is a number.
- **R7** (`delivery`). An endpoint that has not given the answer that R6 requires is pinged again every
  `<ping interval>`.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This was the earlier answer, and R1 rules it out. With 40 shops,
  nobody can read the variables any more.

## Consequences

Negative:

- An installation that has its endpoints only in environment variables does not start after the upgrade until the
  operator has written `webhooks.json` (R1, R2).
- An older service stops the start on a file that uses a newer optional member, although the version is the same (R3,
  R5). In return, a misspelled member never goes unnoticed.
- A shop whose endpoint does not answer the ping gets no webhooks, even if it received them before the upgrade (R6).

Follow-ups:

- Tell the shops to answer `GET <url>/ping` before the service is upgraded.

## Open points

- **O1.** What is `<ping interval>`? The notes behind this record give no value. R7 also assumes that the service repeats
  the ping; the other answer is one ping per start. The approvers of this record decide. This affects R7.
- **O2.** What happens to the events of an endpoint that never answers the ping? No delivery is attempted, so the time
  limit of ADR-0005 R2 never starts, and the events stay in the outbox. The answers are to keep them without a limit or
  to drop them after a set time, which needs a rule that replaces ADR-0001 R1. The approvers of this record decide. This
  affects R6.
- **O3.** Does every mismatch with the schema, and a missing file, stop the start? R2 assumes so. The other answer is to
  skip an invalid endpoint and start with the rest. The approvers of this record decide. This affects R2.
- **O4.** Does a new required member, or a stricter limit on a value, raise the version? Either one can make an existing
  file invalid. The answers are yes and no. The approvers of this record decide. This affects R5.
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

Both points are in the records. I changed ADR-0005 R2 and wrote ADR-0008 for the endpoint file. Both records are `Proposed`.

**The new retry times**

- ADR-0005 is still `Proposed`, so I edited ADR-0005 R2 in place. The old retry times are now ADR-0005 A1, with the reason they were dropped.
- ADR-0006 and ADR-0007 repeated the old half hour. I changed the Context of both, ADR-0006 R2, and the Justification of ADR-0007. They now point at ADR-0005 R2 instead of repeating the time.
- ADR-0002 is accepted, so I left it alone. Its Context still says that a failed webhook is tried again "for about half an hour". Its rules still hold, and longer retries make the outbox more important.

**The endpoint file**

- The schema is in its own file, `internal/config/webhooks.schema.json`, exactly as you gave it. ADR-0008 links to it, so a new optional member needs no new record. The service code still has to load the schema.
- After the upgrade, a shop that does not answer `/ping` gets no webhooks. All 40 shops need to know this beforehand.

**Questions**

The first five are open points in the records, and each blocks the acceptance of its record.

1. ADR-0007 O1: should an endpoint still be switched off only after 3 failed events? One failed event now means the endpoint was away for 24 hours.
2. ADR-0008 O1: how often is an endpoint pinged again when it does not give the right answer? I assumed that the ping is repeated and left `<ping interval>` as a placeholder.
3. ADR-0008 O2: what happens to the events of an endpoint that never answers the ping? As written, they stay in the outbox without a limit.
4. ADR-0008 O3: should a missing file, or any mismatch with the schema, stop the start? Your notes say so only for the version and for unknown members. I assumed yes.
5. ADR-0008 O4: does a new required member, or a stricter limit on a value, raise the version?
6. Why do you want the ping? The notes give no reason, so ADR-0008 has none.
7. Should the ping move to a record of its own? It is an interface with the shops and could change independently of the file. I kept it in ADR-0008 because your notes list it there.
8. May I correct the half-hour sentence in the Context of ADR-0002 as an editorial fix?

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha-256.md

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

The signature of ADR-0003 R2 is an HMAC-SHA1 of the request body alone. Two problems came up with it:

- A shop's auditor no longer accepts SHA-1.
- In November 2026 somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
  first. The signature was still right, because nothing in it depends on the time.

## Decision

We will send a timestamp with each webhook and sign the timestamp and the request body with HMAC-SHA256.

### Rules

#### Timestamp

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which the service sends this
  attempt, as a whole number of seconds since 1970-01-01T00:00:00Z.

#### Signature

- **R2** (`signing`). The signature is the HMAC-SHA256 of the value of `X-Parcel-Timestamp`, a dot (`.`), and the request
  body, in that order, in lowercase hexadecimal. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines how an HMAC
  is computed.

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have to change less. This lets a shop detect a webhook
  that is sent again later, but the auditor still rejects SHA-1. R2 rules it out.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that still checks the old signature rejects every
  webhook signed under R2.
- The service cannot stop a recorded webhook from being sent again. A shop is protected only if it also rejects a webhook
  whose timestamp is too old (R1), and a copy sent before that age still passes.

Follow-ups:

- @shop-support tells the shops how to check the new signature and that they have to reject an old timestamp.
- The platform team replaces ADR-0004 R3, the rule on the key length, in a record of its own. RFC 2104, section 3,
  discourages a key shorter than the output of the hash, which is 32 bytes for SHA-256. That record also has to settle
  the existing keys, which ADR-0004 R2 covers.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs** that names what ADR-0008 replaces and adds.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` carry when a webhook is sent again after a failure? R1 assumes the time of
  each attempt, so every attempt gets a signature of its own. The other answer is the time of the first attempt, and
  shops would then have to accept older timestamps. The approvers of this record decide. This affects R1.
- **O2.** From what age should a shop reject a timestamp? The notes behind this record give no value. The approvers of
  this record decide, and @shop-support passes the value on. This affects no rule, because the check is in the code of
  the shops.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R2 replaces ADR-0003 R2, and ADR-0008 R1 adds the timestamp header.

ADR-0003 is accepted and stays as it is for now. ADR-0003 R2 applies until ADR-0008 is accepted. ADR-0003 then gets a line that points to the new record.

**The timestamp alone does not stop the November problem.** A recorded webhook keeps its valid signature. The shop also has to reject a timestamp that is too old, so I added this to what @shop-support tells the shops.

**Left out of the rules**

- "A shop cannot fake a webhook to another shop, and that stays so after an upgrade of the chart" has no new rule. ADR-0003 R3 (a key for each shop) and ADR-0004 R2 (keys on an upgrade) already ensure it, and both stay in force.
- The key length is a follow-up for the platform team. ADR-0004 is accepted, so they need a new record that replaces ADR-0004 R3. A new default length alone does not help existing shops, because ADR-0004 R2 keeps their 20-byte keys on an upgrade. RFC 2104 discourages keys shorter than 32 bytes for SHA-256.

**Questions**

The first two are open points in the record and block its acceptance.

1. ADR-0008 O1: does a retried webhook get a new timestamp? I assumed that each attempt carries its own sending time.
2. ADR-0008 O2: from what age should shops reject a timestamp?
3. Do all shops switch at the same moment? As your notes read, the signature changes for everyone with one release, and a shop that has not changed its check by then rejects every webhook. If you want a transition period, ADR-0008 needs a rule for it.
