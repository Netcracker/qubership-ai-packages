## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time. A shop's endpoint can be unavailable for hours. Last week, one shop lost
2100 events when its server was down overnight.

### Goals

- **G1**. Give a shop time to recover from an overnight outage and still receive the events it missed.

## Decision

We will mark each webhook with the version of its payload and retry a failed delivery for up to 24 hours.

### Terms

- **attempt**: one request to deliver one event to one endpoint, from the time the service sends it until the service
  receives a response or the attempt ends without one.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If the first attempt gets no 2xx response, the service retries the delivery 5 minutes after
  the first attempt starts. After each retry that gets no 2xx response, the service retries 30 minutes after that
  retry starts. The service starts retries only before the deadline in R4.
- **R3** (`delivery`). An attempt that takes longer than 10 seconds counts as one that gets no 2xx response.
- **R4** (`delivery`). If the service has received no 2xx response for a delivery 24 hours after the first attempt
  starts, it marks the delivery as failed.

### Alternatives considered

- **A1. Retry after 1, 2, 4, 8, and 16 minutes and mark the delivery as failed after the last retry fails.** R2 and
  R4 replace this schedule. The last retry came about 31 minutes after the first attempt, well before the shop
  recovered from the overnight outage (G1).

## Consequences

Negative:

- During a long outage, the service keeps pending events in the outbox longer and sends more requests to the
  unavailable endpoint (R2, R4). This gives the shop more chances to receive each event after it recovers (G1).

## Open points

- **O1.** Should the delivery team measure the delays in R2 from the start of each attempt or from the time it
  fails? R2 assumes the start. The choice affects when a retry runs after a timeout under R3.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. After a failed attempt, the help desk needs to know
whether the service will try again.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`,
  or `failed`.
- **R2** (`console`). The console shows `retrying` from the first failed attempt until the delivery succeeds or the
  service marks it as failed under ADR-0005 R4.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Some shops close and leave their endpoint registered. The service retries each new event for such a shop until the
deadline in ADR-0005 R4.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). An endpoint is switched off when 3 events in a row are marked as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off, and lets the shop
  switch it on again.

### Justification

A restart of the shop's server can interrupt one delivery. Waiting for three failed events gives the shop more
chances to recover before the service switches off the endpoint (R1).

## Consequences

Negative:

- A shop that receives few events can leave an unreachable endpoint registered for a long time before the service
  switches it off (R1). The delay depends on how often events arrive as well as on the deadline in ADR-0005 R4.
````

### File: docs/adr/0008-read-endpoints-from-webhooks-json.md

````markdown
# Read webhook endpoints from `webhooks.json` at startup

## Status

Proposed

## Context

Operators configure endpoints in environment variables. With 40 shops, they have trouble reading the configuration.
A typo in `enabled` once kept an endpoint running for a week.

### Goals

- **G1**. Let operators review and edit the endpoints for all shops in one place.
- **G2**. Catch mistakes in an endpoint's configuration before the service sends it events.

## Decision

We will read webhook endpoints at startup from a versioned JSON file that the operator edits by hand.

### Terms

- **stops startup**: the service exits before it sends any webhook. The configuration reader returns an error to
  the service.

### Rules

#### Loading the file

- **R1** (`config`). At startup, the service reads the endpoint configuration only from `webhooks.json`. A missing
  or unreadable file stops startup. On upgrade, the service uses the same file even if the old endpoint environment
  variables are still set.
- **R2** (`config`). The service reads `version` as a whole number and accepts only version 1. A missing, invalid,
  or unsupported version stops startup. The error names `version` and gives the supported version.
- **R3** (`config`). The service validates `webhooks.json` against
  [the webhook configuration schema](../../internal/config/webhooks.schema.json), including URI format validation.
  Invalid JSON or a violation of the schema stops startup.
- **R4** (`config`). An unknown member at the top level of `webhooks.json` or in an endpoint stops startup. The
  error names the unknown member.
- **R5** (`config`). When an endpoint omits `enabled`, the service treats it as enabled.

#### Changing the format

- **R6** (`config`). Adding an optional member to the webhook configuration schema keeps the same version.
- **R7** (`config`). Removing a member from the webhook configuration schema or changing a member's meaning
  increases the version.

### Implementation notes

Adds no requirement. For R1, copy the endpoint settings from the environment into `webhooks.json` before upgrading.
For R5, apply the default when decoding the file. JSON Schema's `default` annotation alone leaves an omitted member
absent.

### Justification

One file lets an operator review all the endpoints together (G1, R1). Naming an unknown member lets the operator
find a typo even when the intended member is optional (G2, R4, R5).

### Alternatives considered

- **A1. Keep endpoint settings in environment variables.** R1 replaces this arrangement. Operators could no
  longer review the settings reliably across 40 shops (G1).

## Consequences

Negative:

- Operators must prepare `webhooks.json` before upgrading. An installation with only the old environment variables
  stops at startup (R1). This gives operators one place to check which endpoints the service uses (G1).
- An older service stops at startup if the file uses an optional member that its schema lacks, even when the
  version matches (R2, R4, R6). This catches typos at the cost of requiring operators to upgrade the service
  before using the new member.

## Open points

- **O1.** Should the service team require `webhooks.json` on every installation, including one with no endpoints,
  or treat a missing file as an empty list? R1 assumes the file is required.
- **O2.** Should the service team enable an endpoint when `enabled` is absent, or require the operator to set it
  explicitly? R5 assumes the schema's default applies. Requiring an explicit value would also change R3.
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

I updated ADR-0005 R2 and added ADR-0005 R4 for the failure deadline. I also updated ADR-0006 R2 and the timing assumptions in ADR-0006 and ADR-0007. Three deliveries can overlap, so three failures alone give no minimum duration for an outage.

ADR-0008 covers the file and its schema. I propose a separate record for checking an endpoint with `GET <url>/ping` before using it. That check governs delivery even when the file is valid. Should I draft it with `{"status":"ok","uptime":<seconds>}` as the required response? If the check fails, should the service retry it, wait for a restart, or stop startup?

The file's `enabled` and `events` settings and the proposed ping check can all exclude an endpoint from delivery. Should the file define which endpoints count as registered for each event, or should those cases override ADR-0001 R1? An override needs a replacement for ADR-0001 R1. The replacement and the records that depend on it would need acceptance together. ADR-0007 R1 also needs to account for that choice.

Three questions block acceptance of the drafts. Should retry delays run from the start of an attempt or from its failure? Should a missing file stop startup even for an installation with no endpoints? Should an omitted `enabled` activate the endpoint as the schema's default suggests?

I checked the revisions against the supplied records. Who should review them independently?

## Request 2

### File: docs/adr/0008-sign-webhooks-with-a-timestamp-and-hmac-sha256.md

````markdown
# Sign webhooks with a timestamp and HMAC-SHA256

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md).
  ADR-0008 R2 replaces ADR-0003 R2. ADR-0008 R1 adds the timestamp header.

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to
a shop eight days after the original request. The signature still verified because it covered only the body.

### Goals

- **G1**. Meet the auditor's requirement to move away from SHA-1.
- **G2**. Let a shop reject a recorded webhook sent again eight days later.

## Decision

We will include a timestamp in each webhook and sign the timestamp and request body with HMAC-SHA256.

### Rules

#### Signature

- **R1** (`signing`). Each webhook carries `X-Parcel-Timestamp` with the time the service signs the request,
  expressed as whole seconds since January 1, 1970, at 00:00:00 UTC in decimal ASCII.
- **R2** (`signing`). The service computes HMAC-SHA256 with the receiving shop's signing key. The input is the
  exact bytes of the `X-Parcel-Timestamp` value, one ASCII dot (`.`), and the exact bytes of the request body,
  in that order. The service encodes the result in lowercase hexadecimal.

### Implementation notes

Adds no requirement. For R2, see [RFC 2104, HMAC: Keyed-Hashing for Message Authentication](https://www.rfc-editor.org/rfc/rfc2104).
For R1 and R2, a shop can verify the signature against the header value and raw body before parsing the body.

### Justification

Signing the timestamp prevents someone who recorded a webhook from changing its timestamp without invalidating
the signature (R2). A shop can reject the eight-day replay if it checks the age of the signed timestamp (G2).

### Alternatives considered

- **A1. Keep the signature over the request body alone.** R2 replaces this choice. The recorded webhook still
  verified eight days later because the signature gave the shop no way to check its age (G2).
- **A2. Sign the timestamp and body with HMAC-SHA1.** Shops would have less code to change and could check the
  age of the webhook. R2 rules this out because the auditor rejects SHA-1 (G1).

## Consequences

Negative:

- Every shop must change its signature verification code. A verifier that computes HMAC-SHA1 over the body
  alone rejects the new signature (R1, R2). The change lets shops meet the audit requirement and check the age
  of a signed request (G1, G2).

Follow-ups:

- Have @shop-support tell every shop how to update its verifier for R1 and R2.
- Have the platform team review the generated key length in ADR-0004 R3 against the requirements for R2.
- On acceptance, add a backlink under Related ADRs in ADR-0003 naming the replacement of ADR-0003 R2 by
  ADR-0008 R2 and the addition of ADR-0008 R1.

## Open points

- **O1.** Should the signing team use the time of each signing attempt or the time of the first attempt for all
  retries? R1 assumes the time of each signing attempt. The choice also affects R2.
- **O2.** Should the signing team use decimal ASCII for the timestamp or another encoding? R1 assumes decimal
  ASCII. The choice fixes the bytes that R2 signs.
- **O3.** Should the service team switch all shops at once after they update their verifiers, or let each shop
  switch separately? R1 and R2 assume a single switch. A staged switch needs a rule for which signature each
  shop receives during the transition.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2. The existing rule binds until the proposal is accepted. Three choices block acceptance. Should retries get a fresh timestamp or reuse the first one? Is decimal ASCII the intended encoding? Should all shops switch together or one at a time?

A signed timestamp lets a shop detect an old request only if its verifier checks the age. What maximum age and clock tolerance should @shop-support give shops? Should shops also reject duplicates within that interval?

The cross-shop guarantee already has a basis in ADR-0003 R3 and ADR-0004 R2. I treated it as a reason to check the upgrade against those rules. HMAC-SHA256 accepts a 20-byte key. What key length or security requirement does the platform team need to meet? If the team changes the chart's default, I propose a separate ADR replacing ADR-0004 R3 and addressing existing keys on upgrade.
