## Request 1

### File: docs/adr/0001-handle-taxsvc-responses-for-invoice-lines.md

````markdown
# Use `taxsvc` responses to distinguish exempt invoice lines from lines with a tax rate

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests a tax rate from `taxsvc` 2.3 for each invoice line. The tax office requires the words
`Tax exempt` on lines for deliveries to exempt jurisdictions.

### Goals

- **G1**. Show the tax office which invoice lines qualify for an exemption, even when a taxable line would also
  incur zero tax.

### Premises

- **P1** (R1, R2). For an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with `{"status":"EXEMPT"}` and no
  `rate`. The vendor documents this response in the [2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt).
  During a one-day preview of 2.4 in the vendor's sandbox in October, `taxsvc` returned
  `{"status":"OK","rate":0}` for an exempt jurisdiction. The worker printed 0% tax and omitted `Tax exempt`
  on the test invoices. CI passed, and the accountant spotted the omission a week later.

## Decision

We will use the exemption status to identify exempt lines, apply explicit rates, and hold invoices for clerk
review when the worker can do neither.

### Rules

#### Tax treatment for each invoice line

- **R1** (`internal/tax`, `internal/invoice`). When `taxsvc` returns HTTP 200 with `status` set to `EXEMPT`
  and no `rate`, the worker charges no tax on the line and prints `Tax exempt` beneath it.
- **R2** (`internal/tax`, `internal/invoice`). When a `taxsvc` response includes a `rate`, the worker applies
  that rate to the line, including when the rate is zero.
- **R3** (`internal/tax`, `internal/invoice`). When a `taxsvc` response matches neither R1 nor R2, the worker
  holds the entire invoice for a clerk to review.

### Confirmation

- **R1**. `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process and checks
  that the line has no tax and that `Tax exempt` appears beneath it.
- **P1**. In CI, `TestTaxExemptContract` starts the vendor's `taxsvc:2.3` container and requests the rate for
  an exempt jurisdiction. It checks for HTTP 200 and a body with `status` set to `EXEMPT` and no `rate`.

### Justification

A zero rate alone gives the worker no basis for printing the exemption notice (G1, R1, R2). Clerk review keeps
the worker from issuing an invoice when the response supplies neither an exemption nor a rate (R3).

## Consequences

Negative:

- If the vendor adopts the preview response, the worker will omit the exemption notice on affected lines
  (P1, R2). The contract test checks the 2.3 image, so it can pass while the sandbox returns a different
  response. I propose reviewing the decision before upgrading `taxsvc` or when the vendor changes its
  exemption response.
````

### Message to the user

ADR-0001 is **Accepted** as of December 14, 2026, following @invoice-lead’s sign-off. The mock test covers ADR-0001 R1, and the vendor container test checks ADR-0001 P1 for version 2.3. The supplied tests leave the rate and clerk-review branches without named checks.

Would you like a reading guide in `docs/adr/README.md`? It would require every change under the paths it maps to end both its commit message and pull request description with the applicable `Implements` or `Defers` trailers when the change delivers or defers rules.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-the-browser.md

````markdown
# Use the `scan-push` workflow for uploads from the browser extension

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages. They want to complete the upload in Chrome or Firefox,
including tracking progress over a WebSocket. A typical box contains about 400 pages and takes about
25 minutes to upload. A batch of 12 pages fills the network link at a branch archive.

### Goals

- **G1**. Let archivists upload a box and track its progress from the browser.
- **G2**. Use the available bandwidth at a branch archive.
- **G3**. Give archivists the same retry and help desk instructions they get from `scan-push` when the
  intake service refuses a WebSocket upgrade.

### Premises

- **P1** (R3). The intake service accepts a session token for the full upload, including any delays.
  If the token expires before the last batch, the service can reject the remaining pages.
- **P2** (R4). The intake service returns HTTP 429 when it has no free slot for a progress WebSocket.
  If it uses another status for that condition, the extension stops the box and directs the archivist
  to the help desk.
- **P3** (R4). The extension can distinguish HTTP 429 from other WebSocket upgrade refusals in both
  Chrome and Firefox. If a browser reports only a generic connection failure, the extension cannot
  choose between retrying and stopping the box.

## Decision

We will use the `scan-push` workflow in the extension for page batches, session tokens, and handling
refusals of the progress WebSocket upgrade.

### Terms

- **Box**. The pages an archivist submits together in one upload.

### Rules

#### Intake requests

- **R1** (`src/upload`, `src/progress`). The extension sends every request for a box, including the
  WebSocket upgrade request, to the host `intake.example.org` over TLS.

#### Page uploads

- **R2** (`src/upload`). The extension sends 12 pages per batch. If fewer than 12 pages remain in the
  box, the extension sends all remaining pages in the final batch.
- **R3** (`src/upload`). At the start of each box, the extension obtains one session token and uses it
  for every batch of that box without renewing it.

#### Progress over WebSocket

- **R4** (`src/progress`). When the intake service refuses a WebSocket upgrade with HTTP 429, the
  extension waits 30 seconds and retries the upgrade. For any other HTTP refusal of the upgrade, the
  extension stops the box and directs the archivist to call the help desk.

### Justification

The batch size uses the available bandwidth at a branch archive (G2, R2). Reusing the session token
keeps the upload on one session for the whole box (R3). Retrying when the service has no free slot
lets the archivist wait for capacity without calling the help desk (G3, R4, P2).

## Open points

- **O1**. Can @intake-owner verify P1 for R3? A session policy for `https://intake.example.org` or a
  recorded upload against that service needs to establish how long the token remains valid, including
  during delays.
- **O2**. Can @intake-owner verify P2 for R4? An intake API specification or a recorded upgrade
  attempt against `https://intake.example.org` with all slots occupied needs to establish the HTTP
  status the service returns.
- **O3**. Can @extension-dev verify P3 for R4? A browser API specification or recorded tests in the
  target versions of Chrome and Firefox need to show how the extension distinguishes HTTP 429 from
  another refused upgrade.
````

### Message to the user

ADR-0001 is **Proposed** despite @scan-lead’s December 16, 2026 sign-off. Three checks block acceptance.

- Can @intake-owner provide the session policy or a recorded upload showing how long a token stays valid through delays? A typical box takes about 25 minutes. ADR-0001 O1
- Can @intake-owner provide the intake specification or a recorded response showing that a full service refuses the WebSocket upgrade with HTTP 429? ADR-0001 O2
- Can @extension-dev show how the extension distinguishes HTTP 429 from other upgrade refusals in both Chrome and Firefox? The standard browser `WebSocket` API exposes a connection error without the HTTP response status. ADR-0001 O3

Would you like a reading guide in `docs/adr/README.md`? It would require every change under the paths it maps to end both its commit message and pull request description with the applicable `Implements` or `Defers` trailers when the change delivers or defers rules.

## Request 3

### File: docs/adr/0001-use-python-csv-for-the-nightly-stock-list.md

````markdown
# Use Python's `csv` module to write the nightly stock list

## Status

Accepted

### Date

2026-12-10

## Context

A comma in a product name pushed the price into the wrong column in the nightly stock list.

### Goals

- **G1**. Keep each product name and price in its own column when the name contains a comma.

## Decision

We will use the `csv` module from Python's standard library to write the nightly stock list.

### Rules

#### Writing stock rows

- **R1** (`stock/export.py`). The nightly stock export uses a writer from Python's `csv` module to
  serialize every product row.

### Justification

The `csv` writer quotes fields that contain the delimiter, so a comma inside a product name stays
within that field (G1, R1).

### Alternatives considered

- **A1. Join the fields of each row with commas.** This was the previous approach. A CSV reader
  interpreted the comma in a product name as a field separator (G1). R1 rules out joining the fields
  by hand.
````

### Message to the user

ADR-0001 is **Accepted** as of December 10, 2026, following @stock-lead’s sign-off. I treated ascending `sku` order as a separate decision because it supports line-by-line comparisons across nights. Would you like a second ADR for that choice, with `test_rows_are_sorted_by_sku` in `tests/test_export.py` as confirmation?

Would you like a reading guide in `docs/adr/README.md`? It would require every change under the paths it maps to end both its commit message and pull request description with the applicable `Implements` or `Defers` trailers when the change delivers or defers rules.
