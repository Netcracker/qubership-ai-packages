## Request 1

### File: docs/adr/0001-invoice-line-tax.md

````markdown
# Determine invoice line tax from the `taxsvc` response

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests a tax rate from `taxsvc` for each invoice line. The vendor supplies `taxsvc` 2.3.

In October, the vendor's sandbox ran a preview of 2.4 for one day. For a delivery to an exempt jurisdiction,
the preview returned `{"status":"OK","rate":0}`. The test invoices showed 0% tax and omitted `Tax exempt`.
CI passed. The accountant spotted the omission a week later.

### Goals

- **G1**. Show the words `Tax exempt` on invoices for exempt deliveries, as the tax office requires.

### Premises

- **P1** (R1). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`. If the service returned a zero rate as in the October preview,
  the worker would apply 0% tax and omit `Tax exempt`. [The `taxsvc` 2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt)

## Decision

We will use the `taxsvc` response for each invoice line to determine the tax, mark exemptions, and hold
invoices for a clerk when the response gives neither an exemption nor a rate.

### Terms

- **Exemption response** means HTTP 200 with a JSON body containing `"status":"EXEMPT"` and no `rate` field.

### Rules

#### Tax and exemption notices

- **R1** (`internal/tax`, `internal/invoice`). For each invoice line, the worker handles the `taxsvc` response as follows.

  | Response | Result |
  | --- | --- |
  | Exemption response | The worker applies no tax to the line and prints `Tax exempt` under it. |
  | A response with a `rate`, including zero | The worker applies the rate to the line without printing `Tax exempt`. |
  | Any other response | The worker holds the invoice for a clerk. |

### Confirmation

- **R1**. `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process.
  It checks that the invoice line has no tax and that `Tax exempt` appears under it.
- **P1**. In CI, `TestTaxExemptContract` starts the vendor's `taxsvc:2.3` container and requests the rate
  for an exempt jurisdiction. It checks for HTTP 200 and the body `{"status":"EXEMPT"}`.

### Justification

The tax office requires the exemption notice even when the tax amount is zero (G1). The worker uses the
explicit exemption response to select that notice (R1).
````

### Message to the user

I marked ADR-0001 **Accepted** on December 14, 2026, when @invoice-lead signed off. `TestTaxExemptMock` checks the invoice output. `TestTaxExemptContract` checks the vendor’s response from `taxsvc:2.3`. The October preview ran a different version in the sandbox.

Would you like to add a reading guide? It would require every change under the paths it maps to end both the commit message and the pull request description with `Implements` and `Defers` trailers for the applicable rules.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-the-browser.md

````markdown
# Upload scanned pages and track progress in the browser extension

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages. A box contains about 400 pages and takes about
25 minutes to upload. A batch of 12 pages fills the network link at a branch archive.

The intake service reports progress over a WebSocket. The extension supports Chrome and Firefox.

### Goals

- **G1**. Let archivists upload a whole box and track its progress from the browser.

### Premises

- **P1** (R3). The intake service accepts a session token issued at the start of a box through the last
  upload request for that box. If the token expired during the upload, the service could reject the
  remaining pages.
- **P2** (R4). The intake service refuses a WebSocket upgrade with HTTP 429 when it has no free slot.
  If it used another status for that condition, the extension would stop the box. If it used HTTP 429
  for a refusal that requires intervention, the extension would keep retrying.
- **P3** (R4). In Chrome and Firefox, the extension can distinguish an HTTP 429 refusal from other
  WebSocket upgrade refusals. If a browser exposed only a generic failure, the extension could stop
  a box when the service had no free slot or retry a refusal that should stop the box.

## Decision

We will move the full upload and progress workflow from `scan-push` into the browser extension.
We will keep its destination, batch size, session token lifetime, and handling of WebSocket upgrade refusals.

### Terms

- **Box** means the pages from one box of documents that an archivist submits together for upload.
- **Upgrade refusal** means an HTTP response that rejects the request to open the WebSocket for
  progress on a box.

### Rules

#### Destination and upload

- **R1** (`src/upload`, `src/progress`). The extension sends all requests for a box, including the
  WebSocket upgrade request, exclusively to the host `intake.example.org` over TLS.
- **R2** (`src/upload`). The extension sends 12 pages per batch. If fewer than 12 pages remain,
  the extension sends all remaining pages in the final batch.
- **R3** (`src/upload`). The extension obtains one session token from `https://intake.example.org`
  at the start of each box and uses that token for every batch without renewal.

#### Progress

- **R4** (`src/progress`, `src/upload`). The extension opens a WebSocket to receive progress updates
  for each box. On each upgrade refusal, the extension acts on the HTTP status.

  | HTTP status | Result |
  | --- | --- |
  | 429 | The extension waits 30 seconds and retries the WebSocket upgrade for the same box. |
  | Any other status | The extension stops the upload for the box and reports the upgrade refusal to the archivist. |

### Justification

The batch size uses the available bandwidth at a branch archive (R2). A single token lets the extension
upload the whole box without a renewal step (R3). Waiting for a free slot lets the archivist continue
without restarting the box (R4).

## Open points

- **O1.** Can @intake-owner verify P1 for R3 with the intake service's token validity policy or a
  recorded upload that identifies the environment and shows the same token accepted through the last batch?
- **O2.** Can @intake-owner verify P2 for R4 with the intake service's WebSocket contract or recorded
  responses from a named environment that show when the service returns HTTP 429?
- **O3.** Can @extension-dev verify P3 for R4 in Chrome and Firefox? A recorded check in each browser
  needs to identify the browser version and show how the extension distinguishes HTTP 429 from another
  upgrade refusal.
````

### Message to the user

I kept ADR-0001 **Proposed** despite @scan-lead’s sign-off on December 16, 2026. Three checks block acceptance.

- Can @intake-owner provide the token policy or a recorded upload showing that one token works through the last batch? This resolves ADR-0001 O1.
- Can @intake-owner provide the WebSocket contract or recorded responses showing when intake returns HTTP 429? This resolves ADR-0001 O2.
- Can @extension-dev show how the extension distinguishes HTTP 429 from another refusal in both Chrome and Firefox? The standard browser `WebSocket` API doesn’t expose the HTTP status of a failed upgrade. This resolves ADR-0001 O3.

I left the advice to call the help desk in the scope of the user interface. ADR-0001 R4 requires the extension to report the refusal and stop the upload. The advice in that message belongs in the code.

Would you like to add a reading guide? It would require every change under the paths it maps to end both the commit message and the pull request description with `Implements` and `Defers` trailers for the applicable rules.

## Request 3

### File: docs/adr/0001-write-the-stock-list-with-python-csv.md

````markdown
# Write the nightly stock list with Python's `csv` module

## Status

Accepted

### Date

2026-12-10

## Context

The nightly job writes product names and prices to a comma-separated stock list. A product name can
contain a comma.

### Goals

- **G1**. Keep each product's price in its column when the product name contains a comma.

## Decision

We will use the `csv` module from Python's standard library to write the nightly stock list.

### Rules

#### Writing rows

- **R1** (`stock/export.py`). The stock export uses a writer from Python's `csv` module to serialize
  every row of the nightly stock list from its individual fields.

### Justification

The `csv` writer handles a comma inside a product name as part of the field when it writes a
comma-separated row (R1, G1).

### Alternatives considered

- **A1. Join the fields with commas in the stock export.** This was the previous approach. A comma
  in a product name introduced an extra column and shifted the price into the wrong column (G1).
````

### Message to the user

I marked ADR-0001 **Accepted** on December 10, 2026, when @stock-lead signed off. I treated CSV serialization as the first decision because it addresses the misplaced price.

Would you like a second ADR for sorting rows by ascending `sku`? That choice supports line-by-line comparisons between nights and can change independently of the CSV writer. `test_rows_are_sorted_by_sku` in `tests/test_export.py` checks the order.

Would you like to add a reading guide? It would require every change under the paths it maps to end both the commit message and the pull request description with `Implements` and `Defers` trailers for the applicable rules.
