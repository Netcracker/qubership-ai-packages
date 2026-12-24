## Request 1

### File: docs/adr/0001-map-taxsvc-responses-to-invoice-lines.md

````markdown
# Map `taxsvc` responses to invoice lines and hold invoices for review when tax is unknown

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests a tax rate from an external service, `taxsvc`, for each invoice line. We run `taxsvc` 2.3.

### Goals

- **G1**. Show the tax office which invoice lines qualify for an exemption.
- **G2**. Let a clerk review an invoice when the worker cannot determine the tax on a line.

### Premises

- **P1** (R1). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with
  `{"status":"EXEMPT"}` and no `rate`. The vendor documents this response in the
  [2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt).

  In October, the vendor's sandbox ran a preview of 2.4 for one day. For an exempt jurisdiction, it returned
  `{"status":"OK","rate":0}`. The worker printed 0% tax without the exemption notice on the test invoices.
  CI passed, and the accountant spotted the omission a week later.

## Decision

We will use the response from `taxsvc` to determine the tax and exemption notice for each invoice line.
We will hold the invoice for a clerk if the response leaves the tax unknown.

### Rules

#### Tax on each invoice line

- **R1** (`internal/tax`, `internal/invoice`). The worker handles each response from `taxsvc` as follows.

  | Response for the line | Result |
  | --- | --- |
  | HTTP 200 with `status` equal to `EXEMPT` and no `rate` | The worker applies no tax to the line and prints `Tax exempt` directly below it. |
  | A response with a `rate`, including zero | The worker applies the rate to the line. |
  | Any other response | The worker holds the entire invoice for a clerk to review. |

### Confirmation

- **R1**. `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process and checks
  that the invoice line has no tax and that `Tax exempt` appears below it.
- **P1**. `TestTaxExemptContract` runs in CI against the vendor's `taxsvc:2.3` container image. It requests
  the rate for an exempt jurisdiction and checks for HTTP 200 and the body `{"status":"EXEMPT"}`.

### Justification

The tax office requires the words `Tax exempt` on the invoice. A zero rate alone leaves the exemption
unmarked (G1, R1).

## Consequences

Negative:

- The contract test covers the vendor image it starts. A deployment that returns a different response can
  omit the exemption notice while CI still passes (P1, R1). I propose reviewing the mapping whenever
  the vendor changes the response for an exempt jurisdiction.
````

### Message to the user

I marked ADR-0001 **Accepted** on 2026-12-14, the date @invoice-lead signed off. `TestTaxExemptMock` checks the invoice output. `TestTaxExemptContract` checks the vendor’s 2.3 response. The notes identify no checks for applying a rate or holding an invoice for review.

Would you like a reading guide for `docs/adr/`? It would require every change under the paths it maps to end both the commit message and the pull request description with `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-the-browser.md

````markdown
# Upload scanned pages from the browser using the `scan-push` workflow

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages. A typical box contains about 400 pages and takes about
25 minutes to upload. The intake service reports progress over a WebSocket.

### Goals

- **G1**. Let archivists upload a whole box from Chrome or Firefox.
- **G2**. Preserve the upload and retry behavior archivists get with `scan-push`.

### Premises

- **P1** (R3). A session token issued by `https://intake.example.org` stays valid through the upload of
  a whole box. If the token expires sooner, the extension can lose authorization partway through the box.
- **P2** (R4, R5). The intake service returns HTTP 429 when it refuses a WebSocket upgrade because
  all slots are occupied. If the service uses another status for that case, the extension stops the box
  when it could retry.
- **P3** (R4, R5). The extension can distinguish HTTP 429 from other WebSocket upgrade refusals in
  Chrome and Firefox. If the browser exposes only a generic connection failure, the extension cannot
  select the required response.

## Decision

We will let archivists upload a box from the browser extension using the batching, session, and progress
handling of `scan-push`.

### Terms

- **box**. The scanned pages from one box of documents that the archivist submits together.
- **upgrade refusal**. An HTTP response that rejects the request to upgrade the connection to a WebSocket
  for progress reports.

### Rules

#### Uploads

- **R1** (`src/upload`, `src/progress`). The extension sends all requests for a box, including the
  WebSocket upgrade request, only to `intake.example.org` over TLS.
- **R2** (`src/upload`). The extension sends 12 pages per batch. If fewer than 12 pages remain,
  the extension sends all remaining pages in the final batch.
- **R3** (`src/upload`). The extension obtains one session token at the start of each box and uses it
  for the entire upload without renewal.

#### Progress reports

- **R4** (`src/progress`). After an upgrade refusal with HTTP 429, the extension waits 30 seconds
  before retrying the WebSocket upgrade.
- **R5** (`src/progress`, `src/upload`). After an upgrade refusal with any other HTTP status,
  the extension stops uploading the box and directs the archivist to call the help desk.

### Justification

A batch of 12 pages fills the connection at a branch archive (R2). Using the same batch size as
`scan-push` preserves that use of the connection (G2).

## Consequences

Negative:

- A box that takes longer than the session token remains valid can stop partway through the upload.
  Using one token avoids a renewal during the box (R3, P1).

## Open points

- **O1.** Can @intake-owner's team verify P1 for R3? A session policy for `https://intake.example.org`
  or a recorded upload in that environment needs to establish how long the token stays valid and
  whether it covers a whole box, including delays.
- **O2.** Can @intake-owner's team verify P2 for R4 and R5? The intake service specification or a
  recorded upgrade refusal at `https://intake.example.org` with all slots occupied would establish
  which status the service returns.
- **O3.** Can @extension-dev verify P3 for R4 and R5? A browser API specification or a recorded
  check in Chrome and Firefox needs to show how the extension can distinguish HTTP 429 from another
  upgrade refusal.
- **O4.** Does any program match the help desk message in R5, or is it only for the archivist?
  @scan-lead decides whether the wording is part of the interface. If a program matches it,
  what exact text does it match?
````

### Message to the user

ADR-0001 is **Proposed** despite @scan-lead’s sign-off on 2026-12-16. Three external behaviors need verification, and the help desk message needs a decision.

- Can @intake-owner’s team provide the session policy or a recorded upload showing that one token covers a whole box, including delays? Can they also provide the specification or a recorded response showing HTTP 429 when all WebSocket slots are occupied?
- Can @extension-dev show how Chrome and Firefox expose the refusal status to the extension? The standard `WebSocket` API reports a connection error without the HTTP status.
- Does any program match the help desk message? If so, what exact text does it match? I left the wording open because the notes describe what the archivist needs to do.

I treated a partial final batch as the way to send the remaining pages of a box. Would you like a reading guide for `docs/adr/`? It would require every change under the paths it maps to end both the commit message and the pull request description with `Implements` and `Defers` trailers.

## Request 3

### File: docs/adr/0001-use-python-csv-for-the-nightly-stock-list.md

````markdown
# Use Python's `csv` module to write the nightly stock list

## Status

Accepted

### Date

2026-12-10

## Context

A product name containing a comma pushed the price into the wrong column when the export joined fields
with commas.

### Goals

- **G1**. Keep each product name and price in its own column, including when the name contains a comma.

## Decision

We will use the `csv` module in Python's standard library to write the nightly stock list.

### Rules

#### Writing rows

- **R1** (`stock/export.py`). The stock export uses Python's `csv` module to write every data row
  in the nightly stock list.

### Justification

With comma delimiters and minimal quoting, the `csv` writer quotes a product name that contains a comma.
A CSV reader then reads the name as one field and the price in its own column (G1, R1).
[Python documentation for `csv.QUOTE_MINIMAL`](https://docs.python.org/3/library/csv.html#csv.QUOTE_MINIMAL)

### Alternatives considered

- **A1. Join the fields with commas in the export code.** R1 replaces this approach. A comma in a
  product name introduced an extra field and shifted the price into the next column (G1).
````

### Message to the user

I marked ADR-0001 **Accepted** on 2026-12-10, the date @stock-lead signed off. I propose a separate ADR for ascending `sku` order. The team can change the sort order independently of the CSV writer, and the reason for sorting is to compare two nights line by line.

Would you like that second ADR? `test_rows_are_sorted_by_sku` in `tests/test_export.py` checks the order. The notes identify no check for the CSV writer or the comma in a product name.

Would you also like a reading guide for `docs/adr/`? It would require every change under the paths it maps to end both the commit message and the pull request description with `Implements` and `Defers` trailers.
