## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time. A shop's endpoint can be unavailable for a moment or for hours. Last week,
one shop's server was down all night, and the shop lost 2100 events.

### Goals

- **G1**. Give a shop time to recover from an overnight outage and still receive its events.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails for up to 24 hours.

### Terms

- **Attempt**. One request to deliver one event to one endpoint, timed from the start of the request.
- **Delivery**. The first attempt and any retries for one event at one endpoint.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If an attempt gets no 2xx response, the service retries the delivery 5 minutes after the first
  attempt and every 30 minutes after that until the delivery succeeds or the deadline passes. At 24 hours after the
  first attempt, the service marks the delivery as failed if it has yet to succeed. The deadline takes precedence
  over any retry or response still pending.
- **R3** (`delivery`). An attempt that takes longer than 10 seconds counts as an attempt that gets no 2xx response.

### Justification

A shop that recovers overnight can still receive events from before the outage (R2, G1). The first retry gives a
shop a chance to recover from a brief interruption. The longer intervals between later retries limit the number of
requests the service sends during an extended outage (R2).

### Alternatives considered

- **A1. Retry after 1, 2, 4, 8, and 16 minutes, then mark the delivery as failed.** R2 replaces this schedule.
  The last retry would start 31 minutes after the first attempt, well before the shop in last week's outage recovered
  (G1).

## Consequences

Negative:

- A shop that recovers just after a retry can wait almost 30 minutes for the next attempt. The longer interval reduces
  traffic to a server that is still down (R2).
- The service can retain undelivered events for almost a day longer than under A1. This gives the shop time to
  recover (R2, G1).

## Open points

- **O1.** Should the delivery team measure each interval from the start of the preceding attempt or from the time
  that attempt fails? R2 uses the start of the attempt.
- **O2.** Should the delivery team mark an attempt still in progress at the deadline as failed immediately or allow
  it to finish within the timeout in R3? R2 gives the deadline priority.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The help desk needs to distinguish a delivery that the
service can still retry from one that has ended.

## Decision

We will show each delivery and its state in the console.

### Terms

- **Delivery**. As ADR-0005 defines it.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state (`delivered`, `retrying`,
  or `failed`).
- **R2** (`console`). The console shows a delivery as `retrying` from its first failed attempt until the delivery
  succeeds or the service marks it as failed, for at most 31 minutes. While ADR-0005 R2 binds the change, the
  deadline in ADR-0005 R2 takes precedence over the 31-minute limit.

### Justification

The help desk can distinguish a delivery that has ended from one that still has retries left (R1, R2). The console
needs to follow the deadline in ADR-0005 R2 so that it does not report a final result while the service can still
retry the delivery (R2).

## Consequences

Negative:

- While ADR-0005 R2 binds the change, the help desk can wait until the next day for a final result. The shop gets
  more time to recover before the service marks the delivery as failed (R2).

## Open points

- **O1.** Should the console team keep the 31-minute limit when ADR-0005 R2 does not bind the change or use the
  delivery's actual end time in every case? R2 keeps the limit in that case.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer responds

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoint registered. The service retries each new event for such a shop until the
delivery fails. The time it spends on each event depends on the retry schedule in ADR-0005 R2.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). The service switches off an endpoint when it marks the deliveries of 3 consecutive events
  to that endpoint as failed. While ADR-0005 R2 binds the change, its deadline determines when the service can
  count a delivery as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time the service switched it off and lets
  the shop switch it on again.

### Justification

A single failed delivery can result from a restart of the shop's server. Three consecutive failures give the shop
more chances to recover before the service switches off the endpoint (R1). The shop can restore delivery after it
fixes the endpoint (R2).

## Consequences

Negative:

- The service continues to try deliveries to a closed shop until it records the third consecutive failure (R1).
  This gives a shop with a temporary outage a chance to recover without switching the endpoint on again.
- Several deliveries can fail during the same outage. The time it takes to switch off an endpoint therefore depends
  on when the events arrive as well as on the deadline in ADR-0005 R2 (R1).

## Open points

- **O1.** Should the delivery team count consecutive events in the order the service receives them or in the order
  their deliveries end? R1 uses the order the service receives the events.
````

### File: docs/adr/0008-read-webhook-endpoints-from-webhooks-json.md

````markdown
# Read webhook endpoints from `webhooks.json` at startup

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md). ADR-0008 R7 replaces ADR-0001 R1.
  ADR-0008 R1, ADR-0008 R2, ADR-0008 R3, ADR-0008 R4, ADR-0008 R5, ADR-0008 R6, and ADR-0008 R8 add
  requirements for endpoint configuration.

## Context

Operators configure webhook endpoints in environment variables. With 40 shops, they have trouble reading the
configuration. A typo in `enabled` once kept an endpoint running for a week.

### Goals

- **G1**. Let an operator review and edit the endpoints for 40 shops by hand.
- **G2**. Make a typo in a member name visible before the service sends a webhook.

## Decision

We will read the endpoints from `webhooks.json` at startup and validate the file against a versioned JSON Schema.
We will use the settings in each endpoint entry to select the events the service sends there.

### Terms

- **Endpoint entry**. One object in the `endpoints` array of `webhooks.json`.
- **Unknown member**. A member whose name the schema for the file's version does not list in `properties` for the
  object that contains it.
- **Stop startup**. The service exits before it serves a request or sends a webhook. The configuration reader
  returns an error to the caller that starts the service.

### Rules

#### Reading the file

- **R1** (`config`). At startup, the service reads its webhook endpoints only from `webhooks.json`. If the service
  cannot read the file, it stops startup.
- **R2** (`config`). The service accepts only the whole number `1` as the top-level `version` in `webhooks.json`.
  A missing `version` or any other value stops startup.
- **R3** (`config`). An unknown member in `webhooks.json` stops startup. The error names the unknown member.
- **R4** (`config`). The service stops startup if `webhooks.json` is invalid JSON or fails validation against
  [the schema for version 1](../../internal/config/webhooks.schema.json). For an unknown member, R3 takes
  precedence over a generic validation error.

#### Changes to the format

- **R5** (`config`). Adding an optional member to the format of `webhooks.json` keeps the version number.
- **R6** (`config`). Removing a member from the format of `webhooks.json` or changing its meaning raises the version
  number. R6 takes precedence over R5 when one change does both.

#### Selecting endpoints

- **R7** (`delivery`). The service sends each event of a parcel to every endpoint registered for it, with one
  exception for endpoints in `webhooks.json`. The service sends an event to such an endpoint only if the entry's
  `shop` identifies the shop for the parcel, `events` includes the event type, and `enabled` is `true` or absent.

#### Upgrading an installation

- **R8** (`config`). On upgrade, an installation that uses environment variables for its webhook endpoints must
  supply `webhooks.json` before the service starts. If the file is absent, the service stops startup even when
  the environment variables are present.

### Confirmation

- **R2**. The `const` constraint on `version` in [the schema for version 1](../../internal/config/webhooks.schema.json)
  checks the value. The schema also requires the member.
- **R3**. The `additionalProperties` constraints in
  [the schema for version 1](../../internal/config/webhooks.schema.json) reject unknown members at both levels.
- **R4**. Validation against [the schema for version 1](../../internal/config/webhooks.schema.json) checks the
  required members, types, and limits. The validator needs to check `format` as an assertion to validate the URI.

### Implementation notes

Adds no requirement. For R8, an operator can copy each shop's endpoint into an entry in `webhooks.json` before
upgrading. For R7, an entry with no `enabled` member has the same effect on delivery as an entry with
`"enabled": true`. The schema's `default` annotation alone does not insert that value.

### Justification

A file lets an operator keep a shop's URL, event types, and settings together (R1, R4, G1). Naming an unknown member
in the error lets the operator find a misspelling before the service uses the endpoint (R3, G2).

An optional member lets existing files keep their meaning (R5). Removing a member or changing its meaning can
change how the service interprets an existing file. A new version lets the service reject a format it cannot
interpret (R2, R6).

### Alternatives considered

- **A1. Keep the endpoints in environment variables.** R1 rules this out. Operators already have trouble reviewing
  the configuration for 40 shops (G1).
- **A2. Ignore unknown members.** R3 rules this out. An operator who misspells `enabled` can leave an endpoint
  active because the service treats the missing member as `true` (R7, G2).

## Consequences

Negative:

- Operators must prepare a file before upgrading an installation that uses environment variables. A missing file
  stops startup (R8). This gives operators one place to review the endpoints (G1).
- An older service can reject a file that a newer service accepts even when both use version 1. Adding an optional
  member keeps the version number, and the older service rejects the unknown member (R3, R5). Operators get an
  error instead of a silent change in behavior (G2).

Follow-ups:

- On acceptance, add a line under **Related ADRs** in ADR-0001 identifying ADR-0008 R7 as the replacement for
  ADR-0001 R1 and naming the requirements ADR-0008 adds.

## Open points

- **O1.** Should the service team stop startup for a missing or unreadable file and for every schema violation, or
  allow startup with no endpoints or skip invalid entries? R1, R4, and R8 stop startup.
- **O2.** Should the service team require operators to prepare the file before upgrading, or support a transition
  in which the service reads the old environment variables when the file is absent? R1 and R8 require the file.
- **O3.** Should the service team treat an absent `enabled` member as `true` and use `events` as an exhaustive list
  of event types for the endpoint? R7 uses both interpretations. The schema's `default` annotation alone does not
  determine delivery behavior.
- **O4.** Should the service team keep strict validation when an older service reads a new optional member, or
  introduce a way to distinguish a new member from a typo? R3 and R5 keep strict validation at the same version.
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

I updated ADR-0005 R2 and the dependent text in ADR-0006 R2 and ADR-0007 R1. The console’s 31-minute limit gives way to the new deadline while ADR-0005 R2 binds the change. Three consecutive failures can occur during one outage, so I removed the claim that they establish how long the endpoint was down.

I drafted ADR-0008 and put the supplied schema in `internal/config`. ADR-0008 R7 would replace ADR-0001 R1 on acceptance because the file can exclude events or disable an endpoint. ADR-0001 remains accepted and unchanged.

The proposals need decisions on retry timing and attempts still in progress at the deadline (ADR-0005 O1 and ADR-0005 O2), the console’s fallback limit (ADR-0006 O1), and the order in which failures count (ADR-0007 O1). ADR-0008 O1, ADR-0008 O2, ADR-0008 O3, and ADR-0008 O4 cover startup failures, upgrades, endpoint selection, and compatibility with new optional members.

Would you like a separate ADR for checking an endpoint before use? I propose that the service send `GET <url>/ping` and use the endpoint only after it receives `{"status":"ok","uptime":<seconds>}`. Should a failed check keep just that endpoint out of use or stop startup? The check governs when an endpoint becomes eligible for delivery and can change independently of the file format.

## Request 2

### File: docs/adr/0008-sign-the-timestamp-and-body-with-hmac-sha256.md

````markdown
# Sign the timestamp and body of each webhook with HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md). ADR-0008 R2 replaces
  ADR-0003 R2. ADR-0008 R1 adds the timestamp header.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November, someone sent a recorded `parcel.delivered` webhook to a
shop a second time, eight days after the original delivery. The signature still matched because the signed input
covered only the body.

[RFC 2104](https://www.rfc-editor.org/rfc/rfc2104) defines how to compute an HMAC.

### Goals

- **G1**. Meet the shop's audit requirement.
- **G2**. Let a shop detect a recorded webhook that someone resends days later.

## Decision

We will send a timestamp with each webhook and use HMAC-SHA256 to sign the timestamp and the request body.

### Terms

- **Timestamp**. The time the service signs a webhook, expressed as whole seconds since January 1, 1970,
  at 00:00:00 UTC.
- **Request body**. The exact bytes the service sends as the HTTP request body.

### Rules

#### Webhook signature

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the timestamp in decimal digits.
- **R2** (`signing`). The service computes HMAC-SHA256 with the signing key of the shop that receives the webhook.
  The input consists of the bytes of the `X-Parcel-Timestamp` value, one ASCII dot (`.`), and the request body,
  in that order. The service writes the result in lowercase hexadecimal in `X-Parcel-Signature`.

### Implementation notes

Adds no requirement. For R2, a shop can use the header value as received and the raw body before decoding the
payload. Re-encoding the JSON can change the bytes the service signed.

### Justification

HMAC-SHA256 meets the auditor's requirement to move away from SHA-1 (R2, G1). Signing the timestamp lets a shop
check the age of the webhook and detect a change to the timestamp when it verifies the signature (R1, R2, G2).

The choice of key in R2 depends on the separation of shops' keys in ADR-0003 R3. A shop that knows its own key
cannot use it to sign a webhook for another shop. The chart's treatment of existing keys on upgrade in ADR-0004 R2
preserves that separation.

### Alternatives considered

- **A1. Sign the timestamp, a dot, and the request body with HMAC-SHA1.** Shops could keep their existing hash
  algorithm and check the age of a recorded webhook (G2). The auditor would still reject SHA-1 (G1). R2 rules
  out this option.

## Consequences

Positive:

- A shop can reject the November replay by checking the signed timestamp against a limit shorter than eight days
  (R1, R2). A signature check alone would still accept an exact copy of the original request.

Negative:

- Every shop must change its signature check. A shop that still checks the old signature will reject webhooks
  signed under R2. The change meets the audit requirement and lets the shop check the age of a webhook (G1, G2).

Follow-ups:

- `@shop-support` will tell shops how to update their signature checks and explain the need to check the age of
  a webhook.
- The platform team will review the generated key length in ADR-0004 R3 and propose a separate decision for
  the chart.
- On acceptance, add a line under **Related ADRs** in ADR-0003 identifying ADR-0008 R2 as the replacement for
  ADR-0003 R2 and ADR-0008 R1 as the added requirement.

## Open points

- **O1.** Should the signing team use the time of each signing attempt or the time of the first attempt for every
  retry? R1 and R2 use the time the service signs each webhook.
- **O2.** Should the service team and shops agree on a common maximum age and allowance for clock differences,
  or should each shop choose its own limits? R1 and R2 supply the signed timestamp. The shops' choice determines
  which recorded requests they reject.
- **O3.** Should the service team and shops switch together or support a transition during which shops can verify
  both signature formats? R2 specifies the new format for every webhook.
````

### Message to the user

I drafted ADR-0008 as a proposal. On acceptance, ADR-0008 R2 replaces ADR-0003 R2 and ADR-0008 R1 adds the timestamp header. ADR-0003 stays accepted and unchanged until then.

A recorded webhook still passes the signature check if someone resends it unchanged. To reject the eight-day replay, shops need to check the signed timestamp against an age limit. Should shops choose their own limits or use a common limit and allowance for clock differences? Should retries get a fresh timestamp, and should shops support both signature formats during the switch? These questions are open in ADR-0008 O1, ADR-0008 O2, and ADR-0008 O3.

The platform team’s key-length decision belongs in a separate chart ADR. HMAC-SHA256 can use a 20-byte key. What length does the platform team require, and should the change apply only to new keys or also rotate existing keys? Rotation on upgrade would require replacing ADR-0004 R2 as well as revisiting ADR-0004 R3.

The background record is [ADR-0001: Push events to the shops](docs/adr/0001-push-events-to-the-shops.md).
