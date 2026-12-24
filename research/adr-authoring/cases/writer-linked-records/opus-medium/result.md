## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. An outage can also last
much longer: in December 2026, the server of a shop was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after its first attempt and then every
  30 minutes. When the delivery has not succeeded 24 hours after its first attempt, it is marked as failed and is no
  longer retried.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before it.** This was the earlier answer of this record, and
  R2 reverses it. The last retry came 31 minutes after the first attempt, so a shop lost events in any longer outage.

## Consequences

Negative:

- The service makes up to 49 attempts for an event that a shop never accepts, and keeps the event for 24 hours (R2). In
  return, a shop that was down for a night still gets its events.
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

Some shops close and leave their endpoint registered. The service then retries every new event of such a shop until the
event is marked as failed under ADR-0005 R2.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

The count in R1 was chosen so that a restart of the shop's server, which could fail a single event, does not switch off
the endpoint. With the retry schedule of ADR-0005 R2, a restart no longer fails an event, so O1 asks whether the count
stays.

## Open points

- **O1.** After how many failed events in a row is an endpoint switched off? The answers are 3, as R1 has it, or 1,
  because a single failed event already means that the endpoint accepted no attempt for the whole retry period. A count
  of 3 still protects an endpoint that is up and rejects one particular event. A count of 1 also changes the Decision
  sentence. The team decides. Affects R1.
````

### File: docs/adr/0008-keep-endpoints-in-a-versioned-file.md

````markdown
# Keep the endpoints in a versioned `webhooks.json`

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md): ADR-0008 R6 adds which endpoints are
  registered for an event, the set of endpoints that ADR-0001 R1 is about.

## Context

The endpoints of 40 shops are in environment variables. A typo in `enabled` once kept an endpoint running for a week,
because nothing reported the unknown name.

## Decision

We will keep the endpoints in `webhooks.json`, a file with a versioned format that the operator edits by hand and the
service reads at its start.

### Terms

- **format**: what [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json) accepts.
- **member**: a name in any JSON object of `webhooks.json`, at the top level or in an entry.
- **entry**: one object in the array `endpoints`.
- **stops the start**: the process exits with an error before it sends a webhook. Code that reads the file meets this by
  returning an error.

### Rules

#### Reading the file

- **R1** (`config`). The service reads the endpoints at its start from `webhooks.json` and from no other source,
  environment variables included.
- **R2** (`config`). A missing `webhooks.json` stops the start, and the error names the file. This includes an upgraded
  installation that still has its endpoints in environment variables.
- **R3** (`config`). A `webhooks.json` that does not match the format stops the start, and the error names the member at
  fault.
- **R4** (`config`). The service reads version 1 of the format. A `webhooks.json` with any other `version` stops the
  start.
- **R5** (`config`). A member that the format does not know stops the start, and the error names the member.

#### Meaning of an entry

- **R6** (`config`). An entry registers its endpoint for the events listed in `events`, for the parcels of the shop in
  `shop`. An entry with `enabled` set to `false` registers its endpoint for no event.

#### Changing the format

- **R7** (`config`). A change to the format that adds an optional member keeps `version`. A change that removes a member
  or gives it another meaning raises `version`.

### Implementation notes

Adds no requirement. Embed the schema file in the `internal/config` package and validate `webhooks.json` against it. In
JSON Schema draft 2020-12, a validator treats `format` as an annotation by default, so turn on format assertion to catch
a malformed `url`. A validator does not fill in the `default` of `enabled` either, so the code that reads an entry has
to do it.

A file with one endpoint looks like this:

```json
{
  "version": 1,
  "endpoints": [
    {
      "shop": "example-shop",
      "url": "https://shop.example.com/parcels",
      "events": ["parcel.delivered", "parcel.returned"],
      "enabled": false,
      "note": "Off until the shop has moved its server"
    }
  ]
}
```

To migrate an installation, write its endpoints into `webhooks.json` before the upgrade.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** This was the earlier answer, and R1 rejects it. With 40 shops,
  nobody can read the variables any more.

## Consequences

Negative:

- A mistake in one entry stops the service for every shop (R3, R5). In return, the operator learns of the mistake at the
  start and not from a shop.
- An edit of `webhooks.json` takes effect only at the next start (R1).
- An older release cannot start with a file that uses an optional member added later, although `version` is the same
  (R5, R7). Before a rollback, the operator has to remove the member from the file.

Follow-ups:

- When this record is accepted, add a line under **Related ADRs** of ADR-0001 that names what ADR-0008 R6 adds.

## Open points

- **O1.** What happens when `webhooks.json` is missing, or breaks the format in a way that neither R4 nor R5 covers,
  such as an entry without `url`? R2 and R3 assume that both stop the start. The other answers are to start without
  endpoints when the file is missing, and to skip an entry that breaks the format. The team decides. Affects R2 and R3.
- **O2.** Does a new required member, or a narrower set of accepted values, raise `version`? Either change makes the
  service reject files that were valid before. The answers are yes and no, and R7 covers neither change yet. The team
  decides. Affects R7.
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

Both decisions are in the records, except for the ping, which I left out (see below). ADR-0005 has the new retry schedule, and ADR-0008 is a new `Proposed` record for `webhooks.json`.

**Retry schedule**

- **ADR-0005 R2** has the new schedule. The record is still `Proposed`, so I edited it in place. The old schedule is now ADR-0005 A1, with the reason it lost.
- **ADR-0006 R2** and its Context gave 31 minutes as the limit. They now follow ADR-0005 R2, so a delivery can show `retrying` for up to 24 hours.
- **ADR-0007** relied on the half hour in its Context and Justification, so I corrected both. The rule itself, ADR-0007 R1, is unchanged, but its reason no longer holds, because a restart of a shop's server no longer fails an event. A dead endpoint is now also switched off after 24 hours at the earliest.
- **ADR-0002** is accepted, so I did not change it. Its Context still says that a failed webhook is tried again "for about half an hour". Its rules still hold, but that sentence needs an editorial fix.

**The file with the endpoints**

- The format is in `internal/config/webhooks.schema.json`, exactly as you gave it, so that the code can load it. ADR-0008 links to it and holds only the decisions behind it.
- ADR-0008 R6 spells out what `events`, `shop`, and `enabled` mean. Please check that it matches what you agreed.

**The ping is not in ADR-0008.** `GET <url>/ping` decides when an endpoint may be used, not how the endpoints are stored, so I propose a separate record. It would also have to replace ADR-0001 R1, which is accepted and has the service send events to every registered endpoint. That record needs these answers:

- What happens to an endpoint that does not answer the ping, or answers something else? Is it pinged again, and what happens to its events until then?
- Do all 40 shops have to add `/ping` before the upgrade?
- What does the service use `uptime` for?

**Questions**

1. Should an endpoint still be switched off after 3 failed events in a row, or after 1 (ADR-0007 O1)?
2. Should a missing file, or an entry that breaks the format in some other way, stop the start? I assumed yes (ADR-0008 O1).
3. Does a new required member, or a narrower set of accepted values, raise `version` (ADR-0008 O2)?
4. Does an endpoint that was switched off under ADR-0007 R1 stay off after a restart when its entry in the file is enabled? No record settles this yet.
5. Shall I write the separate record for the ping?
6. Shall I fix the outdated sentence in ADR-0002?

Questions 1 to 3 are open points, so ADR-0007 and ADR-0008 cannot be accepted until they are answered.

## Request 2

### File: docs/adr/0008-sign-timestamp-and-body-with-sha256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds the header with the timestamp.
- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)
- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

The auditor of a shop no longer accepts SHA-1, the hash function that ADR-0003 R2 uses.

In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
first. The signature was still right, because it covers the request body alone.

## Decision

We will sign the time of sending together with the request body, using HMAC-SHA256.

### Terms

- **HMAC-SHA256**: the HMAC that [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines, with SHA-256 as its hash
  function.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time of the delivery attempt, in
  whole seconds since 1970-01-01T00:00:00Z. A retry carries the time of the retry.
- **R2** (`signing`). The signature in `X-Parcel-Signature` is the HMAC-SHA256 of the value of `X-Parcel-Timestamp`, a
  dot (`.`), and the request body, joined in this order, in lowercase hexadecimal.

### Justification

Without the signing key, nobody can put a new timestamp on a recorded webhook and keep its signature right (R2). A shop
can therefore refuse a webhook whose timestamp is too old.

### Alternatives considered

- **A1. Add the timestamp and stay with HMAC-SHA1.** Shops would have to change less, and a shop could refuse an old
  webhook. Rejected by R2, because the shop's auditor would still not accept the signature.

## Consequences

Negative:

- Every shop has to change the code that checks the signature. A shop that has not changed it finds the signature of
  every webhook wrong (R2). O3 asks whether there is a transition.
- The service cannot stop a replay by itself. A shop that does not check the age of the timestamp still accepts a
  recorded webhook, and a shop that does check it accepts a replay within the age it allows.

Follow-ups:

- @shop-support tells every shop how to check the new signature and to refuse a webhook whose timestamp is too old (O2).
- The platform team replaces the default key length of ADR-0004 R3 with one that fits HMAC-SHA256.
- When this record is accepted, add a line under **Related ADRs** of ADR-0003 that says that ADR-0008 R2 replaces
  ADR-0003 R2 and that ADR-0008 R1 adds the header with the timestamp.

## Open points

- **O1.** Which time does `X-Parcel-Timestamp` hold? R1 assumes the time of each attempt, so a retry is signed again.
  The other answer is the time of the first attempt. A shop would then have to accept timestamps as old as the longest
  retry period of ADR-0005 R2. The team decides. Affects R1.
- **O2.** From which age should a shop refuse a webhook? The limit has to allow for the difference between the clocks of
  the service and the shop, and the answer to O1 sets how much more it has to allow. The team decides together with
  @shop-support. Affects no rule, only what the shops are told.
- **O3.** Do all shops change over at once? R2 assumes that every webhook has the new signature from one release on. The
  other answer is a transition in which a shop that has not changed its code still gets a signature it can check. The
  team decides together with @shop-support. Affects R2.
````

### Message to the user

I wrote ADR-0008 as a `Proposed` record. ADR-0008 R2 replaces ADR-0003 R2, and ADR-0008 R1 adds the header `X-Parcel-Timestamp`. ADR-0003 is accepted, so I left it as it is. ADR-0003 R2 stays in force until ADR-0008 is accepted, and ADR-0003 then gets a line that names the replacement.

**The new signature does not stop a replay by itself.** The recorded webhook would still have a correct signature eight days later. Each shop also has to refuse an old timestamp, so @shop-support needs to tell the shops that too.

**What I handled differently from your notes**

- **No shop can fake a webhook to another shop:** I wrote no rule for this, because accepted rules already cover it. ADR-0003 R3 gives each shop its own key, and ADR-0004 R2 covers the keys on an upgrade. ADR-0008 changes neither.
- **Key length:** this is a follow-up for the platform team. ADR-0004 is accepted, so they need a new record that replaces ADR-0004 R3. RFC 2104 strongly discourages keys shorter than the hash output, which is 32 bytes for SHA-256. A new default would reach only new shops, because ADR-0004 R2 keeps the existing keys. The platform team therefore also has to decide what happens to the existing 20-byte keys.

**Questions**

1. Is the timestamp the time of each attempt, with every retry signed again? I assumed so (ADR-0008 O1).
2. From which age should shops refuse a webhook (ADR-0008 O2)?
3. Do all shops switch at once, or is there a transition? I assumed all at once, so a shop that has not changed its code by then finds every signature wrong (ADR-0008 O3).

ADR-0008 cannot be accepted until these three are answered.
