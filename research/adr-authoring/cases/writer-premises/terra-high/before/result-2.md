## Request 1

### File: docs/adr/0001-handle-tax-service-responses.md

````markdown
# Handle invoice tax using the tax service response

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker uses the independently operated `taxsvc` 2.3 to determine tax for each invoice line. The vendor's
[2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt) specifies an HTTP 200 response with
`{"status":"EXEMPT"}` and no `rate` for an exempt jurisdiction. The tax office requires the words `Tax exempt` on an
exempt line.

In an October preview of `taxsvc` 2.4, the vendor's sandbox returned `{"status":"OK","rate":0}` for an exempt
jurisdiction. Test invoices showed 0% tax without the exemption words. CI passed, and the accountant found the difference
a week later.

## Decision

We will determine the tax treatment of each invoice line from the `taxsvc` response and hold invoices whose responses
cannot be used.

### Rules

#### Tax treatment

- **R1** (`tax`, `invoice`). When `taxsvc` returns HTTP 200 with `status` equal to `EXEMPT` and no `rate`, the worker
  puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). When a `taxsvc` response contains a `rate`, the worker applies that rate to the line.
- **R3** (`tax`, `invoice`). When a `taxsvc` response meets neither R1 nor R2, the worker holds the invoice for a
  clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` supplies the exempt response through an in-process HTTP server and checks the invoice
  line and its exemption text.
- **R1**: `TestTaxExemptContract` checks the HTTP status and body returned for an exempt jurisdiction by the
  `taxsvc:2.3` container. It checks the vendor response, not the resulting invoice line.

### Justification

The exemption response produces the wording required by the tax office (R1). A response with a rate supplies the
rate to apply (R2). Holding other responses gives a clerk a chance to resolve them before the invoice proceeds (R3).

### Alternatives considered

- **A1. Treat a zero rate as an exemption.** The 2.4 preview returned a zero rate for an exempt jurisdiction, but the
  supplied notes do not establish that every zero rate denotes an exemption. R1 uses the 2.3 exemption response instead.

## Consequences

Negative:

- A change in the vendor's response can change the invoice output even when the 2.3 container check passes. The preview
  response produced a line without the exemption words.
````

### Message to the user

The ADR records the signed-off decision as accepted. `TestTaxExemptContract` checks the pinned 2.3 response; it does not check the preview response or the full path from the vendor container to the invoice.

Would you like a reading guide for the ADRs? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-upload-scans-from-the-browser.md

````markdown
# Upload scanned pages from the browser extension

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages and want to upload them from a browser. The extension supports
Chrome and Firefox and sends traffic to `https://intake.example.org`. The intake service belongs to the team of
@intake-owner.

A box contains about 400 pages and takes about 25 minutes to upload. The 12-page batches used by `scan-push` fill the
connection at a branch archive. The intake service reports progress over a WebSocket and refuses an upgrade with
HTTP 429 when it has no free slot.

## Decision

We will let the browser extension take over the upload flow, using the batching, session, and progress handling
described here.

### Terms

- **Box**: the pages submitted together in one upload session.

### Rules

#### Upload

- **R1** (`upload`). The extension sends pages to `https://intake.example.org` in batches of at most 12 pages, with
  full batches of 12 where enough pages remain.
- **R2** (`upload`). The extension obtains one session token at the start of a box and uses it for the box without
  renewing it.

#### Progress

- **R3** (`progress`). The extension receives intake progress over a WebSocket.
- **R4** (`progress`). When the intake service refuses a progress WebSocket upgrade with HTTP 429, the extension
  waits 30 seconds before trying the upgrade again.
- **R5** (`progress`, `upload`). When the intake service refuses a progress WebSocket upgrade with a response other
  than HTTP 429, the extension stops the box and reports the refusal to the archivist.

### Justification

The batch size uses the branch archive connection in the same way as `scan-push` (R1). One token per box follows the
existing upload flow (R2). WebSocket progress and the response to a refused upgrade also follow that flow
(R3, R4, R5).

### Alternatives considered

- **A1. Renew the session token during a box.** The selected flow uses one token for the box, as `scan-push` does (R2).

## Consequences

Negative:

- A box depends on one token remaining usable for its upload. The notes do not establish the token's lifetime or what
  the extension should do if it expires.

## Open points

- **O1.** Does the intake service guarantee that a token remains usable for a box taking about 25 minutes? If a token
  expires, should the extension stop the box or start a new box with a new token? @scan-lead and @intake-owner need to
  settle the intake contract and the extension's response. This affects R2.
````

### Message to the user

The ADR remains proposed because **ADR-0001 O1** leaves the session behavior unresolved. @scan-lead signed off on the supplied flow, but the notes do not establish the token lifetime or the response to expiry.

I left out the instruction to call the help desk from **ADR-0001 R5**: advice in a human-readable diagnostic is wording for the implementation, while the rule requires the refusal to be reported.

Would you like a reading guide for the ADRs? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 3

### File: docs/adr/0001-write-stock-lists-with-python-csv.md

````markdown
# Write stock lists with Python's csv module

## Status

Accepted

### Date

2026-12-10

## Context

The nightly stock list is a CSV file. When the job joined fields with commas itself, a product name containing a comma
shifted the price into the wrong column.

## Decision

We will write the nightly stock list with Python's standard-library `csv` module.

### Rules

#### CSV output

- **R1** (`export`). The stock list writer uses Python's standard-library `csv` module to write the nightly CSV rows.

### Justification

The `csv` module handles field quoting when a product name contains a comma (R1), preserving the column boundary that
the previous writer lost.

### Alternatives considered

- **A1. Join field values with commas.** A product name containing a comma shifted the price into the wrong column.
  R1 requires the `csv` module instead.

## Consequences

Negative:

- The job depends on the `csv` module's serialization behavior for its output format.
````

### Message to the user

The ADR records the signed-off CSV writer decision as accepted. The supplied test checks row order; it does not establish that a name containing a comma is serialized into the correct field.

The ascending `sku` order serves a separate purpose and can change for a different reason. Would you like a second ADR for sorting the stock list to support line-by-line comparison?

Would you like a reading guide for the ADRs? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
