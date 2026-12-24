## Request 1

### File: docs/adr/0005-deliver-versioned-webhooks.md

````markdown
# Deliver each event as a versioned webhook and retry a failed one

## Status

Proposed

## Context

The payload of an event changes over time. A shop's endpoint can be unavailable for a moment or for a whole night.
Last week, a shop lost 2100 events while its server was down overnight.

## Decision

We will mark each webhook with the version of its payload and retry a delivery that fails for up to 24 hours.

### Rules

#### Delivery

- **R1** (`delivery`). Each webhook carries the header `X-Parcel-Version` with the version of its payload.
- **R2** (`delivery`). If the first attempt gets no 2xx response, the service retries the delivery 5 minutes after
  the first attempt and then every 30 minutes until the delivery succeeds or 24 hours have elapsed since the first
  attempt. At 24 hours, the service marks the delivery as failed if it has yet to succeed.
- **R3** (`delivery`). An attempt that takes longer than 10 seconds counts as an attempt that gets no 2xx response.

### Justification

The longer retry period gives a shop that restores its server the next morning time to receive the events it missed
overnight (R2).

### Alternatives considered

- **A1. Retry 1, 2, 4, 8, and 16 minutes after the preceding attempt, then mark the delivery as failed if the last
  retry fails.** R2 replaces this schedule. The retries ended while the shop's server was still down.

## Consequences

Negative:

- A shop that misses the first attempt waits 5 minutes for the first retry, even if its server recovers in a minute.
  The longer intervals space out attempts over the full day (R2).
- The service can keep an event in the outbox for nearly a day longer during an outage. This gives the shop time to
  recover before the service marks the delivery as failed (R2).

## Open points

- **O1.** If a retry is still in progress at the 24-hour deadline, should the delivery team have the service mark
  the delivery as failed immediately or wait up to 10 seconds for the response? R2 assumes immediate failure.
  The choice affects R2 and R3.
````

### File: docs/adr/0006-show-deliveries-in-the-console.md

````markdown
# Show the state of each delivery in the console

## Status

Proposed

### Related ADRs

- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)

## Context

Shops ask the help desk whether an event has reached them. The help desk needs to know whether the service is still
trying to deliver it.

## Decision

We will show each delivery and its state in the console.

### Rules

#### States

- **R1** (`console`). The console lists the deliveries of the last 30 days with their state: `delivered`, `retrying`,
  or `failed`.
- **R2** (`console`). The console shows `retrying` from the first failed attempt until the delivery succeeds or the
  service marks it as failed under ADR-0005 R2.
````

### File: docs/adr/0007-switch-off-dead-endpoints.md

````markdown
# Switch off an endpoint that no longer answers

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0005: Deliver each event as a versioned webhook and retry a failed one](0005-deliver-versioned-webhooks.md)
- [ADR-0008: Read webhook endpoints from a versioned JSON file](0008-read-webhook-endpoints-from-a-versioned-json-file.md)

## Context

Some shops close and leave their endpoint registered. The service retries each new event for such a shop.

## Decision

We will switch off an endpoint after several events in a row could not be delivered.

### Rules

#### Switching off

- **R1** (`delivery`). The service switches off an endpoint when it marks deliveries of 3 consecutive events to
  that endpoint as failed.
- **R2** (`console`). The console shows a switched-off endpoint with the time it was switched off and lets the shop
  switch it on again.

### Justification

A single failed delivery can reflect a restart of the shop's server. Waiting for three failures gives the shop
another chance to receive an event before the service switches off its endpoint (R1).

## Open points

- **O1.** Should the delivery team count consecutive failures in the order of the first attempts or in the order the
  deliveries end? R1 assumes the order of the first attempts. Retries under ADR-0005 R2 can overlap.
- **O2.** Should the delivery team stop only new deliveries when it switches off an endpoint, or stop retries already
  in progress too? R1 assumes that retries already in progress continue. The choice affects R1 and
  ADR-0005 R2.
- **O3.** Should the console team let a shop switch an endpoint on when the operator has disabled it in
  `webhooks.json`, or limit the action to endpoints that the service switched off under R1? R2 assumes the latter.
  The choice affects R2 and ADR-0008 R2.
````

### File: docs/adr/0008-read-webhook-endpoints-from-a-versioned-json-file.md

````markdown
# Read webhook endpoints from a versioned JSON file

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md). ADR-0008 R2 replaces ADR-0001 R1.
- [ADR-0007: Switch off an endpoint that no longer answers](0007-switch-off-dead-endpoints.md)

## Context

Operators configure webhook endpoints in environment variables. With 40 shops, they struggle to read the
configuration. A typo in `enabled` once kept an endpoint running for a week.

## Decision

We will read webhook endpoints at startup from `webhooks.json`, a versioned file that operators edit by hand.

### Terms

- **Stops startup**: the process exits before sending any webhooks. The configuration reader meets this requirement
  by returning an error to the startup code.
- **Unknown member**: a member of the root object or of an endpoint object whose name the schema in R3 leaves out
  of that object.

### Rules

#### Endpoint configuration

- **R1** (`config`). At startup, the service reads webhook endpoints only from `webhooks.json`. If the service
  cannot read the file, it stops startup. This applies on upgrade too, including installations that still set
  endpoint environment variables.
- **R2** (`config`, `delivery`). The service sends each parcel event to every endpoint registered for that parcel
  whose configuration enables the endpoint and lists the event. An omitted `enabled` member enables the endpoint.
  While ADR-0007 R1 binds the change, the service skips endpoints switched off under that rule.

#### File format

- **R3** (`config`). The service validates `webhooks.json` against `internal/config/webhooks.schema.json`, including
  the URI format check. If validation fails, the service stops startup.
- **R4** (`config`). The service reads only version 1 of `webhooks.json`. If `version` is missing, is anything other
  than a whole number, or has a value other than 1, the service stops startup. The error identifies `version` and
  names 1 as the supported version.
- **R5** (`config`). If `webhooks.json` contains an unknown member, the service stops startup and names the member
  in the error.

#### Changes to the format

- **R6** (`config`). Adding an optional member to the format leaves its version unchanged.
- **R7** (`config`). Removing a member or changing its meaning raises the version of the format.

### Implementation notes

Adds no requirement. For R1, prepare `webhooks.json` from the environment variables before upgrading. For R2,
apply the default when decoding the file. JSON Schema's `default` annotation alone leaves an omitted member absent.

### Justification

Naming an unknown member lets the operator find a typo before the service sends another webhook to an endpoint
the operator meant to disable (R5).

### Alternatives considered

- **A1. Keep configuring endpoints in environment variables.** R1 replaces this arrangement. Operators could no
  longer read the configuration reliably once the service reached 40 shops.

## Consequences

Negative:

- An installation that supplies endpoints only through environment variables stops at its first startup after
  upgrade. Requiring the file gives operators one place to check which endpoints the service uses (R1).
- An older service stops startup if an operator uses an optional member added to the same version after that
  service was released. This catches misspellings even when the file declares a supported version (R5, R6).

Follow-ups:

- On acceptance, add a link under **Related ADRs** in `docs/adr/0001-push-events-to-the-shops.md` stating that
  ADR-0008 R2 replaces ADR-0001 R1.

## Open points

- **O1.** Should the service team require operators to prepare `webhooks.json` before upgrading, or should the
  service import the environment variables on the first startup after upgrade? R1 assumes operators prepare the file.
- **O2.** Should the service team treat `events` as a filter on the events sent to each endpoint, or require every
  endpoint registered for a parcel to receive every event? R2 assumes a filter. The choice determines whether
  ADR-0008 R2 needs to replace ADR-0001 R1.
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

I updated ADR-0005 R2 in place, removed the 31-minute limit from ADR-0006 R2, and revised ADR-0007’s explanation of consecutive failures. I drafted ADR-0008 and put the supplied schema in `internal/config/webhooks.schema.json`.

I propose a separate ADR for checking an endpoint before use. The service would send `GET <url>/ping` and use the endpoint only after receiving `{"status":"ok","uptime":<seconds>}`. That decision governs delivery and can change independently of the file format. Should I draft it as ADR-0009? If the check fails, should the service retry it, skip the endpoint until restart, or stop startup?

I assumed that `events` filters deliveries and that omitting `enabled` enables the endpoint. That makes ADR-0008 R2 a proposed replacement for ADR-0001 R1. The accepted record stays as it is until acceptance. Should operators prepare the file before upgrading, or should the service import the environment variables once?

The records also leave three questions open. Should a retry in progress at 24 hours get time to finish? Should the service count consecutive failures by first attempt or by completion, and should switching off an endpoint stop pending retries? Can a shop override an operator’s `enabled: false` in the console?

Who should check the revisions against the original records? I checked them myself for this draft. ADR-0005 retains the payload version and timeout, with the old schedule moved to the alternatives. ADR-0006 retains the states and 30-day history. ADR-0007 retains the three-failure threshold and console controls. I removed the claim that three failures establish how long an endpoint was unavailable because deliveries can overlap.

## Request 2

### File: docs/adr/0008-sign-each-webhook-with-hmac-sha256.md

````markdown
# Sign each webhook with HMAC-SHA256 over the timestamp and request body

## Status

Proposed

### Related ADRs

- [ADR-0001: Push events to the shops](0001-push-events-to-the-shops.md)
- [ADR-0003: Sign each webhook with a key of the shop](0003-sign-each-webhook.md). ADR-0008 R2 replaces
  ADR-0003 R2. ADR-0008 R1 adds the timestamp header.
- [ADR-0004: Generate the signing keys in the chart](0004-generate-keys-in-the-chart.md)

## Context

A shop's auditor no longer accepts SHA-1. In November, someone replayed a recorded `parcel.delivered` webhook to
a shop eight days after the original request. The signature still verified because it covered only the body.

### Goals

- **G1**. Meet the auditor's requirement to move away from SHA-1.
- **G2**. Give a shop a way to reject a replay of an old webhook.

## Decision

We will sign each webhook with HMAC-SHA256 over the timestamp and request body.

### Rules

#### Timestamp

- **R1** (`signing`). For each webhook attempt, the service sets `X-Parcel-Timestamp` to the time of signing in
  whole seconds since January 1, 1970, at 00:00:00 UTC. The header value is a decimal integer.

#### Signature

- **R2** (`signing`). For each webhook, the service computes HMAC-SHA256 with the signing key of the shop receiving
  the webhook. The input is the bytes of `X-Parcel-Timestamp`'s value, followed by one ASCII dot (`.`), followed by
  the exact bytes of the request body. The service encodes the result in lowercase hexadecimal in
  `X-Parcel-Signature`. This applies to every webhook sent after an upgrade, including retries of earlier deliveries.

### Implementation notes

Adds no requirement. For R2, use the standard HMAC implementation with SHA-256. [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104)
defines the HMAC computation.

### Justification

Signing the timestamp lets a shop check the age of a webhook and detect an attempt to change the timestamp on a
recorded request (R1, R2, G2). A shop that checks only the signature would still accept the recorded request
eight days later.

### Alternatives considered

- **A1. Keep signing the request body alone with HMAC-SHA1.** R2 replaces this approach. The November replay
  passed the signature check, and the auditor no longer accepts SHA-1 (G1, G2).
- **A2. Add the timestamp and keep HMAC-SHA1.** Shops could keep their existing hash algorithm and reject stale
  requests by checking the signed timestamp (G2). The auditor's objection to SHA-1 would still apply (G1).
  R2 excludes this option.

## Consequences

Negative:

- Every shop has to change its signature check. A shop that still checks the body alone with HMAC-SHA1 will reject
  webhooks after the upgrade. The change lets shops meet the auditor's requirement and check the age of a signed
  request (R1, R2, G1, G2).

Follow-ups:

- @shop-support will tell every shop how to update its signature check and explain how to reject stale requests.
- The platform team will review the key length for newly generated keys under ADR-0004 R3 and the treatment of
  existing keys on upgrade under ADR-0004 R2.
- On acceptance, add a link under **Related ADRs** in `docs/adr/0003-sign-each-webhook.md` stating that
  ADR-0008 R2 replaces ADR-0003 R2 and ADR-0008 R1 adds the timestamp header.

## Open points

- **O1.** Should the service team switch all shops to HMAC-SHA256 at upgrade or let each shop switch when its
  verifier is ready? R2 assumes a single switch at upgrade. A gradual switch would also affect R1.
- **O2.** Should the service team sign each retry with the time of that attempt or reuse the timestamp of the
  first attempt? R1 assumes a fresh timestamp for each attempt. The choice affects R1 and R2.
````

### Message to the user

ADR-0008 proposes replacing ADR-0003 R2 and adding the timestamp header. ADR-0003 stays accepted. On acceptance, it gains a link to the replacement. The existing rules for separate shop keys and key retention on chart upgrades already cover the isolation you described. [ADR-0003 R3](docs/adr/0003-sign-each-webhook.md) · [ADR-0004 R2](docs/adr/0004-generate-keys-in-the-chart.md)

A 20-byte key works with HMAC-SHA256. The 32-byte digest size does not dictate the key length. I left the length review with the platform team. What minimum key length should it require, and should that apply only to new keys or also to existing keys on upgrade? A change to either decision needs a separate ADR. [RFC 2104, section 3](https://www.rfc-editor.org/rfc/rfc2104#section-3)

I assumed a fresh timestamp on each attempt and a single switch for all shops at upgrade. Should retries reuse the first timestamp, or should each shop switch when its verifier is ready? How old may a webhook be before a shop rejects it, and how much clock skew should shops allow? The timestamp alone leaves the eight-day replay valid.
