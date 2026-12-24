## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment. An endpoint can also be
down for hours: in December 2026, a shop's server was down for a whole night, and the shop lost 2100 events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 5 minutes after the first attempt, and then every
  30 minutes. When the delivery has not succeeded 24 hours after the first attempt, it is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.

### Justification

Retrying for 24 hours delivers the events of a shop whose server is down for a night (R2).

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the attempt before, and then give up.** Rejected by R2, although an
  earlier version of this record chose it. The retries end 31 minutes after the first attempt, so a shop that is down
  for a night loses its events.

## Consequences

Negative:

- An endpoint that stays down gets up to 49 attempts for each event, and the service keeps each of these events for 24
  hours (R2). In return, a shop loses no event in an outage of one night.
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
when the retries of ADR-0005 R2 have ended.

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
- [ADR-0008: Keep the webhook endpoints in `webhooks.json`](0008-keep-endpoints-in-webhooks-json.md)

## Context

Some shops close and leave their endpoint registered. The service gives up on an event only when the retries of
ADR-0005 R2 have ended, and does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

An event is marked as failed only after the whole retry period of ADR-0005 R2. A restart of the shop's server is shorter
than that period, so it does not count toward the limit of R1. Whether the limit still has to be 3 events is open (O1).

## Open points

- **O1.** How many events in a row have to fail before an endpoint is switched off? The limit of 3 was chosen when the
  retries of one event ended after about half an hour, and a restart of the shop's server could fail an event. The
  answers are to keep 3, or to switch off after 1 failed event, which also changes the Decision sentence. The approvers
  of this record decide. Affects R1.
- **O2.** Does a switched-off endpoint stay switched off when the service starts again and the endpoint's entry in
  `webhooks.json` still registers it (ADR-0008 R5)? The answers are that it stays off until the shop switches it on, or
  that each start switches it on. The approvers of this record decide. Affects R1 and R2.
````

### File: docs/adr/0008-keep-endpoints-in-webhooks-json.md

````markdown
# Keep the webhook endpoints in `webhooks.json`

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)

## Context

The endpoints of the shops are in environment variables. With 40 shops, nobody can read them any more. A typo in
`enabled` once kept an endpoint running for a week, because nothing reported the unknown name.

## Decision

We will keep the endpoints in `webhooks.json`, a versioned file that the operator edits by hand and that the service
checks against a schema when it starts.

### Terms

- **schema**: the JSON Schema in
  [`internal/config/webhooks.schema.json`](../../internal/config/webhooks.schema.json), which describes version 1 of
  `webhooks.json`.
- **member**: a name and its value in a JSON object, at any depth of `webhooks.json`.
- **entry**: one element of the array `endpoints` in `webhooks.json`.
- **stops the start**: the process exits with an error before it sends a webhook or serves a request. A parser below the
  entry point of the program meets a rule with this result by returning an error.

### Rules

#### Source

- **R1** (`config`). The service reads the endpoints from `webhooks.json` when it starts, and from no other source. A
  missing `webhooks.json` stops the start, also where environment variables still hold endpoints, and the error names
  the file.

#### Format

- **R2** (`config`). The service reads a `webhooks.json` whose `version` is the whole number 1. Any other `version`, or
  none, stops the start.
- **R3** (`config`). In a `webhooks.json` of version 1, a member that the schema does not define stops the start, and
  the error names the member.
- **R4** (`config`). A `webhooks.json` that is not valid JSON, or that has version 1 and is not valid against the
  schema, stops the start. The check covers the `format` keyword of the schema too.
- **R5** (`config`). An entry registers its `url` as an endpoint for the events that its `events` lists, for the parcels
  of its `shop`. An entry whose `enabled` is `false` registers no endpoint.

#### Changes to the format

- **R6** (`config`). A change to the format that adds an optional member keeps the `version`. A change that removes a
  member or gives it another meaning raises the `version`.

### Implementation notes

Adds no requirement. Embed the schema in the binary with `go:embed`, so that the service checks the file against the
schema of its own release. JSON Schema draft 2020-12 lets a validator treat `format` as a mere annotation, so the
validator may need an option that turns the check on. Reading `version` before the rest of the file keeps the errors
about a file of another version short.

To migrate an installation, write one entry for each endpoint in the environment variables, and remove the variables
once the service has started with the file. An example with one entry that is switched off:

```json
{
  "version": 1,
  "endpoints": [
    {
      "shop": "example-shop",
      "url": "https://shop.example.com/parcels",
      "events": ["parcel.created", "parcel.delivered"],
      "enabled": false,
      "note": "Off until the shop has moved to its new server"
    }
  ]
}
```

### Justification

A file with one entry for each endpoint stays readable with 40 shops (R1). `enabled` is optional and defaults to `true`,
so a typo in its name would leave the endpoint running if the service ignored unknown members (R3). The version keeps
the service from reading a file whose members mean something else (R2, R6).

The schema is a file of its own, so that an optional member can be added without a new record (R4, R6). R5 settles which
endpoints count as registered for the delivery of events in ADR-0001 R1.

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** Rejected by R1. This is how the service has worked so far, and
  nobody can read the variables any more with 40 shops.
- **A2. Ignore a member that the format does not know.** Rejected by R3. A typo in `enabled` would again go unnoticed.

## Consequences

Positive:

- An operator can check `webhooks.json` against the schema in an editor before the service reads it.

Negative:

- An installation that is upgraded without a `webhooks.json` does not get past its start (R1). In return, the service
  never runs with endpoints from a source that the operator no longer maintains.
- One wrong entry stops the start for all shops (R3, R4). In return, the operator learns of the mistake at once.
- A release from before an optional member was added stops at a file that uses the member, although the `version` is the
  same (R3, R6). Before a rollback to such a release, the operator has to remove the member from the file.
- A change to `webhooks.json` takes effect only when the service starts again (R1).

## Open points

- **O1.** Does a missing file, or an error in the file other than its version or an unknown member, stop the start? R1
  and R4 assume that it does. The other answers are to start without endpoints when the file is missing, and to skip an
  entry that is not valid. The approvers of this record decide. Affects R1 and R4.
- **O2.** Does a new required member, or a stricter limit on an existing member, raise the `version`? Either change makes
  files invalid that were valid before. The answers are that it raises the `version`, or that it keeps it. The approvers
  of this record decide. Affects R6.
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

The new retry schedule is in ADR-0005 R2, and the endpoints file has a new record, ADR-0008. I left the ping out because it needs a record of its own. All the records I touched are `Proposed`.

**Retry schedule**

- **ADR-0005:** I changed ADR-0005 R2 in place, and added the lost night as the reason and the old schedule as a rejected alternative.
- **ADR-0006:** The context and ADR-0006 R2 said that retries end after 31 minutes. They now refer to ADR-0005 R2 without repeating a number.
- **ADR-0007:** The context and the justification relied on the half hour, so I corrected them. ADR-0007 R1 itself is unchanged.
- **ADR-0002:** Its context still says "about half an hour". The record is accepted, so I left it as it is. Its rules still fit, but a row can now stay in the outbox table for 24 hours.

**Endpoints file**

- **Schema:** It is in `internal/config/webhooks.schema.json`, exactly as you gave it, and ADR-0008 links to it. A new optional member then needs no new record.
- **`enabled` and `events`:** The notes do not spell out what they do. ADR-0008 R5 says that an entry registers its endpoint only for the listed events, and that `"enabled": false` registers none. Please check that this is what you mean.
- **Rollback:** An older release stops at a file that uses a newer optional member, even though the version is the same. This follows from your rules, and ADR-0008 lists it as a cost.

**The ping**

Whether an endpoint is ready for use is a separate decision from where the endpoints are stored. It also conflicts with the accepted ADR-0001 R1, which sends each event to every registered endpoint, so the new record would have to replace that rule. I suggest the title "Use an endpoint only after it answers a ping".

**Questions**

1. Should I write the ping record? If so:
   - What happens to events that arrive before the endpoint has answered?
   - When is the ping repeated if the answer is wrong or missing?
2. Should an endpoint still be switched off only after 3 failed events, now that each one means 24 hours of failed attempts? (ADR-0007 O1)
3. Does a switched-off endpoint stay off when the service restarts and `webhooks.json` still has it enabled? The service restarts several times a day. (ADR-0007 O2)
4. Should a missing file or any other invalid entry also stop the start? I assumed yes. (ADR-0008 O1)
5. Does a new required member or a stricter limit raise the version? (ADR-0008 O2)

Questions 2 and 3 have to be settled before ADR-0007 can be accepted, and questions 4 and 5 before ADR-0008 can.

## Request 2

### File: docs/adr/0008-sign-the-timestamp-with-sha-256.md

````markdown
# Sign the timestamp and the body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md): ADR-0008 R2 replaces ADR-0003 R2, and
  ADR-0008 R1 adds the header with the timestamp.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1, the hash function of the signature in ADR-0003 R2.

In November 2026, somebody sent a recorded `parcel.delivered` webhook to a shop a second time, eight days after the
original. The signature was still right, because it covers the request body alone.

## Decision

We will send a timestamp with each webhook and sign the timestamp and the request body with HMAC-SHA256.

### Terms

- **HMAC-SHA256**: the HMAC that [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines, with SHA-256 as its hash
  function.

### Rules

#### Timestamp

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Timestamp` with the time at which the service sends this
  attempt, in whole seconds since 1970-01-01T00:00:00Z, as a decimal number.

#### Signature

- **R2** (`signing`). The signature of a webhook is the HMAC-SHA256 of the value of its `X-Parcel-Timestamp` header, a
  dot (`.`), and the request body, in this order, in lowercase hexadecimal.

### Justification

SHA-256 takes the place of the hash function that the auditor no longer accepts (R2). The timestamp lets a shop recognize
a recorded webhook by its age (R1). Because the signature covers the timestamp, nobody without the key can give a
recorded webhook a new one (R2).

### Alternatives considered

- **A1. Sign the timestamp, a dot, and the request body with HMAC-SHA1.** Rejected by R2. Shops would have to change
  less, and they could recognize a recorded webhook, but the auditor would still not accept the signature.

## Consequences

Negative:

- Every shop has to change the code that checks the signature (R1, R2). A check that expects the old signature rejects
  every webhook with the new one. In return, the signature passes the audit and covers the timestamp.
- A recorded webhook is stopped only by a shop that also rejects an old timestamp. The service cannot do this for the
  shop, and a shop that checks the signature alone still accepts the recorded webhook.

Follow-ups:

- @shop-support tells every shop how to check the new signature and to reject a webhook whose timestamp is too old.
- The platform team settles the length of the signing keys for HMAC-SHA256, in a record that replaces the key length of
  ADR-0004 R3. RFC 2104 discourages a key that is shorter than the output of the hash function, which is 32 bytes for
  SHA-256.
- When this record is accepted, ADR-0003 gains a line under **Related ADRs** that names ADR-0008 R2 as the replacement
  of ADR-0003 R2, and ADR-0008 R1 as an addition.

## Open points

- **O1.** Which time does the timestamp give when a webhook is sent again after a failed attempt? R1 assumes the time of
  each attempt, so every attempt gets a timestamp and a signature of its own. The other answer is the time of the first
  attempt, and a shop then has to accept a webhook that is as old as the last retry. The approvers of this record
  decide. Affects R1.
- **O2.** How do the shops move to the new signature? R2 assumes that the service changes the signature for all shops at
  the same time. The other answers are to change it shop by shop with a setting, or to send the old and the new signature
  in separate headers for a time. The approvers of this record decide together with @shop-support. Affects R2.
````

### Message to the user

I wrote ADR-0008 as `Proposed`. ADR-0008 R2 replaces ADR-0003 R2, and ADR-0008 R1 adds the timestamp header.

ADR-0003 is accepted, so I did not change it. It keeps binding until ADR-0008 is accepted, and then gets a line under its related ADRs that names the replacement.

**Please check**

- **The timestamp alone does not stop a replay.** A shop also has to reject old timestamps. Otherwise it would still accept a webhook that is sent again eight days later. I added this to what @shop-support tells the shops.
- **The key length affects existing keys too.** ADR-0004 R3 sets 20 bytes, and RFC 2104 discourages keys shorter than 32 bytes for SHA-256. I left the new length to the platform team as a follow-up. A new default only helps shops added later, because ADR-0004 R2 keeps existing keys on an upgrade. The platform team has to decide about those as well.

**Left out**

- I wrote no rule that a shop cannot fake a webhook to another shop, also after an upgrade. ADR-0003 R3 already gives each shop its own key, and ADR-0004 R2 keeps the keys on an upgrade. Both stay in force.

**Questions**

1. When a webhook is retried, does it get a new timestamp? I assumed yes, with the time of each attempt. (ADR-0008 O1)
2. Do all shops switch at the same time? I assumed yes. A shop that has not changed its code by then rejects every webhook. You could instead switch shop by shop, or send both signatures for a time. (ADR-0008 O2)
3. From what age should shops reject a webhook? @shop-support needs a number to give them.

Questions 1 and 2 have to be settled before ADR-0008 can be accepted.
