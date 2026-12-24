## Request 1

### File: docs/adr/0001-invoice-line-tax-from-taxsvc.md

````markdown
# Use `taxsvc` responses to calculate line tax and mark exemptions on invoices

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests a tax rate from `taxsvc` for each invoice line. The worker uses version 2.3 of the
vendor's service.

### Goals

- **G1**. Show the tax office the required exemption notice under each exempt line.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with
  `{"status":"EXEMPT"}` and no `rate`. [Vendor API reference for exempt deliveries](https://docs.taxsvc.example/v2.3/rates#exempt)

  During a one-day preview of 2.4 in the vendor's sandbox in October, the service returned
  `{"status":"OK","rate":0}` for an exempt delivery. The worker printed 0% tax without the exemption notice.
  CI passed, and the accountant spotted the missing notice a week later.

## Decision

We will use the response from `taxsvc` to determine the tax and exemption notice for each line. We will hold the
invoice for a clerk when the response gives neither an exemption nor a rate.

### Terms

- **exemption response**: an HTTP 200 response from `taxsvc` with the JSON body `{"status":"EXEMPT"}` and no
  `rate`.

### Rules

#### Tax and exemption notices

- **R1** (`internal/tax`, `internal/invoice`). For an exemption response, the worker charges no tax on the line
  and prints `Tax exempt` directly under it.
- **R2** (`internal/tax`, `internal/invoice`). For a `taxsvc` response with a `rate`, including `0`, the worker
  applies the rate to the line and omits the exemption notice.

#### Clerk review

- **R3** (`internal/tax`, `internal/invoice`). If a line's `taxsvc` response is neither an exemption response nor
  a response with a `rate`, the worker holds the entire invoice for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process and checks that
  the line has no tax and that `Tax exempt` appears under it.
- **P1**: In CI, `TestTaxExemptContract` starts the vendor's `taxsvc:2.3` image and requests a rate for an exempt
  jurisdiction. It checks for HTTP 200 and the body `{"status":"EXEMPT"}` without a `rate`.

### Justification

The explicit exemption status identifies the lines that need the tax office's notice (G1, R1). A rate of zero
alone gives the worker no exemption status to print (R2).
````

### Message to the user

ADR-0001 is **Accepted** as of December 14, 2026, following @invoice-lead’s sign-off. The mock test covers ADR-0001 R1. The contract test checks ADR-0001 P1 against the vendor’s 2.3 image. The supplied tests cover neither the rate branch nor clerk review.

Do you want to add a reading guide that requires every change to the mapped code to end both its commit message and its pull request description with `Implements` or `Defers` trailers when it implements or defers a rule?

## Request 2

### File: docs/adr/0001-upload-scanned-pages-by-box.md

````markdown
# Upload scanned pages from the browser in batches with one session token per box

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages. A typical box contains about 400 pages and takes about
25 minutes to upload. A batch of 12 pages fills the available bandwidth at a branch archive.

### Goals

- **G1**. Let archivists upload a box from Chrome or Firefox.
- **G2**. Use the available bandwidth at a branch archive.

### Premises

- **P1** (R3). The intake service accepts a session token for the full upload of a box. If the token expires
  before the last batch, the extension sends the remaining batches with an expired token and the service can
  reject them.

## Decision

We will upload each box to the intake service in batches and use one session token for the entire box.

### Terms

- **box**: the set of scanned pages an archivist submits together for one upload.

### Rules

#### Upload destination and batch size

- **R1** (`src/upload`). The extension sends every request for a session token or a batch of pages to
  `https://intake.example.org`.
- **R2** (`src/upload`). The extension sends 12 pages per batch. If fewer than 12 pages remain in the box,
  the extension sends all remaining pages in the final batch.

#### Session token

- **R3** (`src/upload`). The extension obtains one session token at the start of each box and uses that token
  for every batch of the box without renewal.

### Justification

The batch size that `scan-push` uses fills the branch archive's connection (G2, R2). One token per box keeps
the extension's session handling consistent with `scan-push` (R3).

## Open points

- **O1.** Can the intake team led by @intake-owner verify P1 for `https://intake.example.org`? A service
  specification or a recorded observation in that environment must establish how long the token remains valid
  and whether it covers the full upload, including delays between batches. This verification affects R3.
````

### Message to the user

ADR-0001 remains **Proposed** despite @scan-lead’s December 16, 2026 sign-off. ADR-0001 O1 blocks acceptance. A typical upload takes about 25 minutes, and the notes give no token lifetime or observation from a named environment. Can @intake-owner provide the service specification or a recorded observation showing that one token covers the full upload, including delays?

I assumed the final batch contains the remaining pages when fewer than 12 are left. Do you want a separate ADR for WebSocket progress in `src/progress`? That decision can change independently of batching and token use. It would cover the intake host, the 30-second retry after HTTP 429, and stopping the box on other upgrade refusals. The help desk advice belongs in the extension’s message.

Do you want to add a reading guide that requires every change to the mapped code to end both its commit message and its pull request description with `Implements` or `Defers` trailers when it implements or defers a rule?

## Request 3

### File: docs/adr/0001-write-stock-lists-with-python-csv.md

````markdown
# Write the nightly stock list with Python's `csv` module

## Status

Accepted

### Date

2026-12-10

## Context

The nightly job writes product names and prices to a CSV file.

### Goals

- **G1**. Keep each product name and price in its own column, including when the name contains a comma.

## Decision

We will use Python's standard library `csv` module to write the nightly stock list.

### Rules

#### CSV output

- **R1** (`stock/export.py`). The stock export uses Python's `csv` module to write every product row.

### Alternatives considered

- **A1. Join the fields with commas in the export code.** This reverses the earlier choice to join fields by
  hand. A comma in a product name split the name across two columns and shifted the price into the wrong
  column (G1). R1 rules out writing rows by hand.
````

### Message to the user

ADR-0001 is **Accepted** as of December 10, 2026, following @stock-lead’s sign-off. I treated CSV output and row order as separate decisions. The test `test_rows_are_sorted_by_sku` checks row order and gives no evidence about CSV quoting.

Do you want a second ADR for sorting rows by ascending `sku` so readers can compare two nights line by line?

Do you want to add a reading guide that requires every change to the mapped code to end both its commit message and its pull request description with `Implements` or `Defers` trailers when it implements or defers a rule?
