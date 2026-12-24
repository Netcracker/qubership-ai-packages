## Request 1

### File: docs/adr/0001-handle-tax-service-responses.md

````markdown
# Handle invoice tax from taxsvc responses

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker uses `taxsvc` 2.3, a service supplied by another company. The tax office requires the words
`Tax exempt` on an exempt line.

In October, a one-day sandbox preview of `taxsvc` 2.4 returned `{"status":"OK","rate":0}` for an exempt jurisdiction.
Test invoices showed 0% tax without the required words. CI passed, and the accountant found the problem a week later.

### Premises

- **P1** (R1, R2). For an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with `{"status":"EXEMPT"}` and no
  `rate`, as documented in the [vendor's 2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt). If the
  service returns an ordinary zero rate for an exempt jurisdiction instead, the worker applies that rate without
  printing the exemption wording.

## Decision

We will determine each invoice line's tax from the `taxsvc` response and hold invoices whose responses cannot be
handled.

### Rules

#### Tax responses

- **R1** (`tax`, `invoice`). When `taxsvc` returns HTTP 200 with `{"status":"EXEMPT"}` and no `rate` for an invoice
  line, the worker puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). When a `taxsvc` response contains a `rate`, the worker applies that rate to the invoice
  line.
- **R3** (`tax`, `invoice`). For a `taxsvc` response covered by neither R1 nor R2, the worker holds the invoice for a
  clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` checks the invoice line produced from a simulated exempt response.
- **P1**: `TestTaxExemptContract` runs against the vendor's `taxsvc:2.3` container in CI and checks the status and
  body returned for an exempt jurisdiction.

## Consequences

Negative:

- The contract test checks `taxsvc` 2.3. It does not detect a change in a different version, such as the 2.4 preview
  observed in the sandbox (P1).
````

### Message to the user

@invoice-lead signed off the record on 2026-12-14. The 2.3 contract test does not establish how a later vendor version represents exemptions.

Would you like a reading guide for the ADRs? It would require changes to governed code to name implemented and deferred rules in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-follow-scan-push-upload-flow.md

````markdown
# Follow the scan-push upload flow in the browser extension

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages. The browser extension is intended to take over the flow. Both use
`https://intake.example.org`, whose service belongs to @intake-owner's team.

A box contains about 400 pages and takes about 25 minutes to upload. Sending 12 pages at a time fills the connection
at a branch archive.

### Premises

- **P1** (R2). A session token obtained at the start of a box remains usable for the box's upload. If it expires
  during the upload, the extension cannot complete the box under R2. The token lifetime and its source have not been
  verified.
- **P2** (R3, R4). The intake service uses HTTP 429 for a WebSocket upgrade refused because no slot is free. If it
  uses another status for that condition, the extension stops the box instead of retrying. The service contract and
  its version have not been verified.
- **P3** (R3, R4). The extension can distinguish an HTTP 429 WebSocket upgrade refusal from other refusals in both
  Chrome and Firefox. If it cannot, it cannot select the outcome required by R3 and R4. The browser mechanism and
  supported versions have not been verified.

## Decision

We will follow the `scan-push` flow for batching, session tokens, and refused progress connections in the browser
extension.

### Terms

- **Box**: the pages submitted together by an archivist as one box of documents.

### Rules

#### Uploads

- **R1** (`upload`). The extension sends pages to `https://intake.example.org` in batches of 12, except for a final
  batch with fewer than 12 pages.
- **R2** (`upload`). For each box, the extension obtains one session token at the start and uses it through the end
  of the box without renewal.

#### Progress connections

- **R3** (`progress`). When the intake service refuses a progress WebSocket upgrade with HTTP 429, the extension
  waits 30 seconds and retries the upgrade.
- **R4** (`progress`). When the intake service refuses a progress WebSocket upgrade with a status other than HTTP
  429, the extension stops the box and tells the archivist to contact the help desk.

### Justification

The extension follows the established command-line flow for uploads and progress (R1, R2, R3, R4). A batch of 12 pages
fills the connection at a branch archive (R1).

## Open points

- **O1.** Can @intake-owner verify P1 with the intake service's token contract and version, including a token's usable
  lifetime for a box? This affects R2.
- **O2.** Can @intake-owner verify P2 against the intake service's versioned WebSocket upgrade contract, including the
  status used when no slot is free? This affects R3 and R4.
- **O3.** Can @extension-dev identify and verify a mechanism that exposes the upgrade refusal status in the supported
  Chrome and Firefox versions, or should the retry and failure behavior use another design? This affects P3, R3, and R4.
````

### Message to the user

@scan-lead signed off on 2026-12-16, but the record remains Proposed until the token lifetime, intake response contract, and browser support for distinguishing upgrade refusals are verified. The repository has no tests yet.

Would you like a reading guide for the ADRs? It would require changes to governed code to name implemented and deferred rules in commit messages and pull request descriptions.

## Request 3

### File: docs/adr/0001-write-stock-list-with-python-csv.md

````markdown
# Write the stock list with Python's csv module

## Status

Accepted

### Date

2026-12-10

## Context

The stock job writes a nightly CSV list. When it joined fields with commas itself, a comma in a product name pushed the
price into the wrong column.

## Decision

We will use Python's standard-library `csv` module to write the stock list.

### Rules

#### CSV output

- **R1** (`export`). The stock list writer uses Python's standard-library `csv` module to serialize its rows.

### Alternatives considered

- **A1. Join fields with commas.** This was the earlier approach. A comma in a product name shifted the price into
  the wrong column; R1 replaces that approach.
````

### Message to the user

@stock-lead signed off the record on 2026-12-10. The notes also describe sorting rows by `sku` so that nightly lists can be compared line by line. That choice has a separate reason to change, so it belongs in a separate ADR; `test_rows_are_sorted_by_sku` checks it.

Would you like a separate ADR for the sort order?

Would you like a reading guide for the ADRs? It would require changes to governed code to name implemented and deferred rules in commit messages and pull request descriptions.
