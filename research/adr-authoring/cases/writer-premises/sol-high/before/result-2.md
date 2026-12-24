## Request 1

### File: docs/adr/0001-interpret-taxsvc-responses-for-invoice-lines.md

````markdown
# Interpret `taxsvc` responses for invoice lines

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests a tax rate from `taxsvc` for each invoice line. The worker uses version 2.3 of the
vendor's service.

For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with the JSON body `{"status":"EXEMPT"}`
and no `rate`. The vendor documents this response in the [2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt).

In October, the vendor's sandbox ran a preview of 2.4 for one day. For an exempt jurisdiction, it returned
`{"status":"OK","rate":0}`. The test invoices showed 0% tax and omitted the exemption notice. CI passed, and
the accountant spotted the omission a week later.

### Goals

- **G1**. Give the tax office the explicit exemption notice it requires on each exempt line.
- **G2**. Keep invoices with unresolved tax treatment out of circulation until a clerk can review them.

## Decision

We will use the response from `taxsvc` to determine the tax treatment of each invoice line and hold the invoice
for review when the response gives neither an exemption nor a rate.

### Terms

- **Exemption response**: HTTP 200 with a JSON body containing only `status` with the value `EXEMPT`.

### Rules

#### Tax treatment

- **R1** (`internal/tax`, `internal/invoice`). For each invoice line, the worker handles the `taxsvc` response
  according to the following cases.

  | Response | Result |
  | --- | --- |
  | Exemption response | The worker applies no tax to the line and prints `Tax exempt` beneath it. |
  | A response with a `rate`, including zero | The worker applies the rate to the line without an exemption notice. |
  | Any other response | The worker holds the entire invoice for a clerk to review. |

### Confirmation

- **R1**. `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process and checks that
  the line has no tax and that `Tax exempt` appears beneath it.

### Justification

The tax office requires the words `Tax exempt` beneath the line (G1). The documented exemption response gives
the worker an explicit basis for printing them (R1). A rate alone gives the worker a value to apply. When the
response provides neither, holding the invoice lets a clerk resolve the tax treatment before release (R1, G2).

### Alternatives considered

- **A1. Treat a zero rate as an exemption.** R1 rejects this interpretation. The October preview returned zero
  for an exempt delivery, but the vendor's 2.3 reference identifies exemptions by `status`. A zero rate alone
  would give the worker no basis for distinguishing an exemption from a taxable line with a zero rate.

## Consequences

Negative

- If the vendor adopts the preview response for exempt deliveries, the worker will apply a zero rate and omit
  the notice (R1). Restricting the notice to explicit exemptions avoids inferring an exemption from a rate alone.
  I propose reviewing R1 before upgrading to a version that changes the exemption response.
````

### Message to the user

ADR-0001 is **Accepted** as of December 14, 2026, following @invoice-lead’s sign-off.

`TestTaxExemptMock` checks the invoice output. `TestTaxExemptContract` checks the vendor’s HTTP status and body against `taxsvc:2.3` in CI. The contract test would miss a change confined to the 2.4 preview. I proposed reviewing the decision before an upgrade that changes the exemption response.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-the-browser.md

````markdown
# Upload scanned pages from the browser

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages to the intake service. They want to complete the same work
from Chrome and Firefox. A box contains about 400 pages and takes about 25 minutes to upload.

Sending 12 pages at a time fills the network link at a branch archive. The intake service reports progress over
a WebSocket. When all slots are occupied, the service refuses the WebSocket upgrade with HTTP 429.

The browser's `WebSocket` API reports a failed upgrade through an error event without exposing the HTTP status
to the event handler. The extension needs another way to distinguish HTTP 429 from other refusals.

### Goals

- **G1**. Let archivists upload a box and monitor progress from the browser.
- **G2**. Use the available bandwidth at a branch archive.
- **G3**. Let archivists continue when the intake service temporarily has no free slot.

## Decision

We will move the upload and progress workflow from `scan-push` into the browser extension. We will retain the
command-line tool's batch size, session scope, and response to refused WebSocket upgrades.

### Terms

- **Box**: the set of scanned pages an archivist submits together in one upload.

### Rules

#### Intake service

- **R1** (`src/upload`, `src/progress`). The extension sends all requests for a box, including the WebSocket
  upgrade, exclusively to the host `intake.example.org` over a secure connection.

#### Page uploads

- **R2** (`src/upload`). The extension sends each box in batches of 12 pages. If fewer than 12 pages remain,
  the extension sends the remaining pages in one final batch.
- **R3** (`src/upload`). At the start of each box, the extension obtains one session token and uses it for the
  entire box without renewal.

#### Progress

- **R4** (`src/progress`). The extension receives progress updates for each box over a WebSocket.
- **R5** (`src/progress`, `src/upload`). When the intake service refuses a WebSocket upgrade for a box, the
  extension handles the refusal according to the HTTP status.

  | HTTP status | Result |
  | --- | --- |
  | 429 | The extension waits 30 seconds after the refusal and retries the WebSocket upgrade. |
  | Any other status | The extension stops the upload for the box and reports the refused upgrade to the archivist. |

### Implementation notes

Adds no requirement. For R5, check whether the extension can observe the upgrade response through `webRequest`
in both browsers and associate it with the failed connection. If the browser hides the status, the intake team
could expose the reason for the refusal through a separate HTTPS request.

### Justification

One intake host serves the full workflow (R1, G1). The batch size that fills a branch archive's link also
applies to browser uploads (R2, G2). A token for the whole box avoids a renewal request during a typical
25-minute upload (R3).

The intake service already reports progress over a WebSocket (R4, G1). HTTP 429 identifies a shortage of
slots, so a delayed retry gives a slot time to open without requiring the archivist to restart the box
(R5, G3). Other refusals stop the upload so the archivist can seek help (R5).

### Alternatives considered

- **A1. Retry every failed WebSocket upgrade after 30 seconds.** R5 rejects this approach. A refusal other than
  HTTP 429 would leave the archivist waiting for a retry when the upload needs attention.
- **A2. Stop the upload on every failed WebSocket upgrade.** R5 rejects this approach. A temporary shortage of
  slots would interrupt the box and require the archivist to intervene (G3).

## Consequences

Negative

- If a session token expires during a box, the extension cannot renew it to continue that upload (R3). In
  return, the extension avoids a renewal request during the box.
- Each HTTP 429 refusal delays the next attempt by 30 seconds, even if a slot opens sooner (R5). The delay
  limits how often the extension requests a slot while the service is busy.

## Open points

- **O1.** How will the extension distinguish HTTP 429 from other upgrade refusals in Chrome and Firefox (R5)?
  @extension-dev needs to establish whether `webRequest` exposes the status in both browsers. If either browser
  hides it, @intake-owner and @scan-lead need to decide whether to add an HTTPS response that identifies the
  refusal or change the retry policy.
````

### Message to the user

ADR-0001 remains **Proposed** despite @scan-lead’s December 16, 2026 sign-off. The browser’s `WebSocket` error event omits the HTTP status, so the extension needs another way to distinguish a full intake service from other refusals.

Can @extension-dev confirm that `webRequest` exposes the upgrade status in both Chrome and Firefox? If either browser hides it, should @intake-owner’s team expose the refusal through HTTPS, or should @scan-lead revise the retry policy?

The record requires the extension to report the refused upgrade. The instruction to call the help desk belongs in the user-facing message because it advises the archivist what to do next.

## Request 3

### File: docs/adr/0001-use-python-csv-for-the-nightly-stock-list.md

````markdown
# Use Python's `csv` module for the nightly stock list

## Status

Accepted

### Date

2026-12-10

## Context

The nightly stock list has a column for the product name and a column for the price. When the export joined
fields with commas, a comma in a product name pushed the price into the wrong column.

### Goals

- **G1**. Keep each product's price in the price column when the product name contains a comma.

## Decision

We will use the `csv` module in Python's standard library to write the nightly stock list.

### Rules

#### CSV output

- **R1** (`stock/export.py`). The stock export uses a writer from Python's `csv` module to serialize every
  row of the nightly stock list.

### Justification

The `csv` writer handles quoting for fields that contain the delimiter (R1). With comma-separated fields, it
can write `Coffee, ground` as one field so the price stays in its column (G1).

### Alternatives considered

- **A1. Join the fields of each row with commas.** R1 rejects this approach. Joining `Coffee, ground` and
  `4.50` produces `Coffee, ground,4.50`. A CSV reader parses three fields, so the price appears in the third
  column instead of the second (G1).

## Consequences

Negative

- A consumer that splits each line on commas will still misread a quoted product name containing a comma.
  Consumers need to parse CSV quoting to get the intended columns (R1, G1).
````

### Message to the user

ADR-0001 is **Accepted** as of December 10, 2026, following @stock-lead’s sign-off.

I propose a separate ADR for sorting rows by ascending `sku`. That decision supports line-by-line comparisons across nights and can change independently of the CSV writer. `test_rows_are_sorted_by_sku` in `tests/test_export.py` checks the order.

Would you like a second ADR for the sort order?
