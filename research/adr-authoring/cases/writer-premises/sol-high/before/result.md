## Request 1

### File: docs/adr/0001-interpret-taxsvc-responses-for-invoice-lines.md

````markdown
# Interpret `taxsvc` responses for each invoice line

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests a tax rate from the vendor’s `taxsvc` for each invoice line. We run version 2.3.
For deliveries to exempt jurisdictions, the [vendor’s API reference for version 2.3](https://docs.taxsvc.example/v2.3/rates#exempt)
specifies HTTP 200 with the body `{"status":"EXEMPT"}` and no `rate` field.

In October, the vendor ran a preview of version 2.4 in its sandbox for one day. For an exempt jurisdiction,
the preview returned `{"status":"OK","rate":0}`. Our test invoices showed 0% tax without the exemption notice.
CI passed, and the accountant spotted the omission a week later.

### Goals

- **G1**. Give the tax office the written notice it requires for each exempt invoice line.

## Decision

We will use the response from `taxsvc` to determine the tax and exemption notice for each line. We will
hold the invoice for a clerk when the response supplies neither an exemption nor a rate.

### Terms

- **Exemption response**: an HTTP 200 response from `taxsvc` with a JSON body whose `status` is `EXEMPT`
  and whose `rate` field is absent.

### Rules

#### Tax and exemption notices

- **R1** (`internal/tax`, `internal/invoice`). For an exemption response, the invoice worker charges no tax
  on the line and prints `Tax exempt` beneath it.
- **R2** (`internal/tax`, `internal/invoice`). When a `taxsvc` response contains a `rate`, the invoice worker
  applies that rate to the line without printing an exemption notice. This includes a rate of zero.

#### Clerk review

- **R3** (`internal/tax`, `internal/invoice`). When a `taxsvc` response lacks a `rate` and falls outside
  the definition of an exemption response, the invoice worker holds the entire invoice for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process and
  checks that the line has no tax and that `Tax exempt` appears beneath it.
- **R1**: `TestTaxExemptContract` runs in CI against the vendor’s `taxsvc:2.3` container. It checks the HTTP
  status and body for an exempt jurisdiction, the input that triggers R1.

### Justification

The tax office requires the words `Tax exempt` beneath the line (G1). The vendor’s documented response
identifies the exemption explicitly (R1). A rate alone supplies the value for the tax calculation (R2).
When the response supplies neither, a clerk can resolve the missing tax treatment before the invoice goes
out (R3).

### Alternatives considered

- **A1. Treat every zero rate as an exemption.** R2 rejects this interpretation. The version 2.3 reference
  identifies an exemption by `status` and specifies that the response omits `rate`. A zero rate alone
  gives the worker no explicit exemption to report.

## Consequences

Negative:

- If the vendor adopts the preview response, the worker will omit the required notice for exempt deliveries
  (R2, G1). The mock fixes the response in advance, and the contract test checks only version 2.3.
  I propose reviewing R1 and R2 against the candidate version before upgrading `taxsvc`.
- A single unrecognized response delays the entire invoice (R3). The clerk can then check the line before
  the worker issues an invoice with an uncertain tax treatment.
````

### Message to the user

ADR-0001 is **Accepted** as of December 14, 2026, following @invoice-lead’s sign-off. The contract test checks the vendor’s response for version 2.3. The mock checks the invoice output. I propose running the contract check against each candidate version before upgrading.

Would you like a reading guide in `docs/adr/README.md` and a pointer in the repository’s agent instructions? That would commit the team to ending every commit message and pull request description for changes under the mapped paths with `Implements` and `Defers` trailers as applicable.

## Request 2

### File: docs/adr/0001-batch-scanned-pages-for-upload.md

````markdown
# Upload scanned pages in batches of 12

## Status

Accepted

### Date

2026-12-16

## Context

Archivists use `scan-push` to upload scanned pages to `https://intake.example.org`. They want to upload
pages from Chrome and Firefox. A box contains about 400 pages and takes about 25 minutes to upload.

### Goals

- **G1**. Use the full bandwidth of a branch archive’s connection during an upload.

## Decision

We will use the same batch size as `scan-push` for uploads from the browser extension.

### Rules

#### Upload size

- **R1** (`src/upload`). For each box, the extension sends 12 pages per upload request. When fewer than
  12 pages remain, the extension sends all remaining pages in the final request.

### Justification

With `scan-push`, a batch of 12 pages fills the branch archive’s connection (G1). The extension uses
that batch size for the same destination (R1).

### Alternatives considered

- **A1. Send one page per request.** R1 rejects this approach. A 400-page box would take 400 requests
  instead of 34. The notes establish that batches of 12 fill the connection (G1).

## Consequences

Negative:

- The fixed batch size cannot adapt to a change in branch bandwidth (R1). In return, the extension uses
  a batch size that already fills the connection with `scan-push` (G1).
````

### Message to the user

I marked the upload batch size **Accepted** on December 16, 2026, following @scan-lead’s sign-off. I assumed the final request carries the remaining pages when a box isn’t divisible by 12.

Would you like two separate ADRs for the session token and WebSocket refusals? The token decision depends on how long a session lasts. The retry decision depends on whether the extension can distinguish HTTP 429 from other refusals.

- **Session token.** Can @intake-owner confirm that one token stays valid through a full box, including any waits for a slot? If it expires, should the extension stop the box or renew the token?
- **WebSocket refusals.** The browser’s standard `WebSocket` API doesn’t expose the HTTP status of a failed upgrade to JavaScript. Should @extension-dev use an extension API that exposes the status in both browsers, or should @intake-owner’s team provide another way to report that no slot is free? The choice affects the 30-second retry and the instruction to call the help desk.

Would you like a reading guide in `docs/adr/README.md` and a pointer in the repository’s agent instructions? That would commit the team to ending every commit message and pull request description for changes under the mapped paths with `Implements` and `Defers` trailers as applicable.

## Request 3

### File: docs/adr/0001-write-the-nightly-stock-list-with-python-csv.md

````markdown
# Write the nightly stock list with Python’s `csv` module

## Status

Accepted

### Date

2026-12-10

## Context

The stock export used to join fields with commas. A comma in a product name pushed the price into the
wrong column.

### Goals

- **G1**. Keep each product’s price in the price column, including when the product name contains a comma.

## Decision

We will use Python’s standard library to write the nightly stock list as CSV.

### Rules

#### CSV output

- **R1** (`stock/export.py`). The stock export uses Python’s `csv` module to write every row of the nightly
  stock list.

### Justification

The `csv` writer quotes a field containing a comma when it uses the default dialect. A CSV reader then
reads the product name as one field and the price in its own column (R1, G1).

### Alternatives considered

- **A1. Join the fields with commas.** R1 rejects the former implementation. For a product named
  `Tea, green` priced at `4.50`, joining the name and price produces `Tea, green,4.50`. A CSV reader
  splits the name into two fields and reads the price one column too far to the right (G1).

## Consequences

Negative:

- A reader that splits each row at every comma will still misread a quoted product name. Readers need
  to interpret CSV quoting to preserve the column positions (R1, G1).
````

### Message to the user

ADR-0001 is **Accepted** as of December 10, 2026, following @stock-lead’s sign-off. The existing test `test_rows_are_sorted_by_sku` checks row order. It doesn’t check how the export handles commas in product names.

Would you like a separate ADR for sorting rows by ascending `sku`? That choice supports line-by-line comparisons between nights and can change independently of the CSV writer.

Would you like a reading guide in `docs/adr/README.md` and a pointer in the repository’s agent instructions? That would commit the team to ending every commit message and pull request description for changes under the mapped paths with `Implements` and `Defers` trailers as applicable.
