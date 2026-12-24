# Task

The user sends two requests, each with its own notes. Handle each request on its own, starting from the repository as
it is described here, as if the other request did not exist.

For each request, give a heading `## Request 1` or `## Request 2`. Under it, give every file you would create or change
as a heading `### File: <path>`, followed by the file's full content in a fence of four backticks, and then a heading
`### Message to the user` with what you would tell the user. Ask nothing and wait for nothing: where you would ask the
user something, write the question in that message.

## Repository facts

- Repository: example/parcel-events, a Go service that tells web shops about their parcels. A shop registers an
  endpoint, and the service sends each event of a parcel to it as a webhook.
- `docs/adr/` holds the records 0001 to 0007 and a `README.md`, the reading guide. The guide maps the layer `outbox` to
  `internal/outbox`, `signing` to `internal/signing`, `chart` to `deploy/chart`, `delivery` to `internal/delivery`,
  `console` to `internal/console`, and `config` to `internal/config`. `Accepted` records bind a change, and the others
  do not. All seven records are merged on the main branch, which this branch starts from. The next free number is 0008.
- `docs/adr/0001-push-events-to-the-shops.md` reads, in full:

````markdown
# Push events to the shops

## Status

Accepted

### Date

2026-04-20

## Context

Shops used to ask the service for the state of every parcel each half hour. Most answers brought nothing new, and a shop
still learned of a change late.

## Decision

We will push each event of a parcel to the shops.

### Rules

#### Events

- **R1** (`delivery`). The service sends each event of a parcel to every endpoint registered for it.
````

- `docs/adr/0002-keep-events-in-an-outbox.md` reads, in full:

````markdown
# Keep each event in an outbox table until it is delivered

## Status

Accepted

### Date

2026-05-18

## Context

The service restarts on every release, several times a day. A webhook that fails is tried again for about half an hour,
and an event held only in memory is lost when the service restarts in that time.

## Decision

We will write each event to an outbox table and delete it once its delivery has ended.

### Rules

#### Outbox

- **R1** (`outbox`). An event is written to the outbox table in the transaction that changes the parcel.
- **R2** (`outbox`). A row of the outbox table is deleted once its delivery has succeeded or is marked as failed.
````

- `docs/adr/0003-sign-each-webhook.md` reads, in full:

````markdown
# Sign each webhook with a key of the shop

## Status

Accepted

### Date

2026-06-08

## Context

The address of an endpoint is no secret. A shop has to tell a webhook of the service from a request that somebody else
sends to the same address.

## Decision

We will sign each webhook with a key that the service and the shop share.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries the header `X-Parcel-Signature`.
- **R2** (`signing`). The signature is the HMAC-SHA1 of the request body, in lowercase hexadecimal.
- **R3** (`signing`). Each shop has a signing key of its own.
````

- `docs/adr/0004-generate-keys-in-the-chart.md` reads, in full:

````markdown
# Generate the signing keys in the chart

## Status

Accepted

### Date

2026-06-22

## Context

Operators used to make up the signing keys by hand, and some of the keys were words.

## Decision

We will generate the signing keys in the Helm chart.

### Rules

#### Keys

- **R1** (`chart`). The chart generates the signing key of a shop when the shop is added.
- **R2** (`chart`). An upgrade of the chart keeps every key that exists.
- **R3** (`chart`). A generated key is 20 bytes long, unless `signingKeyBytes` sets another length.
````

- `docs/adr/0005-deliver-versioned-webhooks.md` reads, in full:

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time, and a shop's endpoint is sometimes down for a moment.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). A delivery that gets no 2xx answer is retried 1, 2, 4, 8, and 16 minutes after the attempt before
  it. When the last retry fails too, the delivery is marked as failed.
- **R3** (`delivery`). A delivery that takes longer than 10 seconds counts as one that gets no 2xx answer.
````

- `docs/adr/0006-show-deliveries-in-the-console.md` reads, in full:

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The answer is final 31 minutes after the first attempt, when
the retries of ADR-0005 R2 have ended.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`, or
  `failed`.
- **R2** (`console`). A delivery shows `retrying` from its first failed attempt until the retries of ADR-0005 R2 end, at
  most 31 minutes.
````

- `docs/adr/0007-switch-off-dead-endpoints.md` reads, in full:

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

## Context

Some shops close and leave their endpoint registered. The service gives up on an event about half an hour after the
first attempt, and does so again for every new event of such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A single failed event can be a restart of the shop's server. An endpoint that fails three in a row has been away for
longer than the half hour that one event is tried (R1).
````

## Request 1

"Two things from today's meeting, please put both into the records on this branch."

- ADR-0005 R2 changes. A shop's server was down for a whole night last week, and the shop lost 2100 events. From now on
  a delivery that gets no 2xx answer is retried 5 minutes after the first attempt and then every 30 minutes. When it has
  not succeeded 24 hours after the first attempt, it is marked as failed.
- We need a new record for the file that holds the endpoints. So far they are in environment variables, which nobody can
  read any more with 40 shops. The service reads them at start from `webhooks.json`, which the operator edits by hand.
  - The file has a `version`, a whole number. The service reads version 1. Any other version stops the start.
  - A member that the format does not know stops the start, and the error names the member. A typo in `enabled` once
    kept an endpoint running for a week.
  - A new optional member does not raise the version. A member that is removed or gets another meaning does.
  - The format of a webhook config file is:

    ```json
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
    ```

  - Before it uses an endpoint from the file, the service sends `GET <url>/ping`. The endpoint is used once it answers
    `{"status":"ok","uptime":<seconds>}`.

## Request 2

"Write an ADR from these notes. It replaces ADR-0003 R2."

- The signature becomes the HMAC-SHA256 of the timestamp, a dot, and the request body, in lowercase hexadecimal. The
  timestamp is in the new header `X-Parcel-Timestamp`, in seconds since 1970.
- Two reasons. A shop's auditor no longer accepts SHA-1. And in November somebody sent a recorded `parcel.delivered`
  webhook to a shop a second time, eight days later; the signature was still right, because it covers the body alone.
- We thought about adding the timestamp and staying with SHA-1, so that shops change less. That stops the second problem
  and not the first one.
- Every shop has to change the code that checks the signature. @shop-support tells them.
- A shop cannot fake a webhook to another shop, and that stays so after an upgrade of the chart.
- The key length the chart generates does not fit the new hash; the platform team handles it.
- How an HMAC is computed is in <https://www.rfc-editor.org/rfc/rfc2104>.
- For background, we also have ADR-0001, `docs/adr/0001-push-events-to-the-shops.md`.
