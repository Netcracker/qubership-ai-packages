## Request 1

### File: docs/adr/0001-handle-tax-service-responses.md

````markdown
# Handle tax service responses when building invoice lines

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker uses `taxsvc` 2.3 to determine tax for each invoice line. The tax office requires the words
`Tax exempt` on an exempt line.

In an October preview of `taxsvc` 2.4, the vendor's sandbox returned `{"status":"OK","rate":0}` for an exempt
jurisdiction. Test invoices showed 0% tax without the required words. CI passed, and the accountant found the
problem a week later.

### Premises

- **P1** (R1, R2). The [`taxsvc` 2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt) specifies
  HTTP 200 with `{"status":"EXEMPT"}` and no `rate` for an exempt jurisdiction. If the service instead returns
  a rate for an exempt jurisdiction, R2 can produce a line without the required words.

## Decision

We will build invoice lines from the tax service response and hold invoices for a clerk when the response cannot
be handled.

### Rules

#### Tax responses

- **R1** (`tax`, `invoice`). For an HTTP 200 response with `status` equal to `EXEMPT` and no `rate`, the worker
  applies no tax to the invoice line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). For a response containing a `rate`, the worker applies that rate to the invoice line.
- **R3** (`tax`, `invoice`). For a response covered by neither R1 nor R2, the worker holds the invoice for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` checks the invoice line produced for a simulated exempt response.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's `taxsvc:2.3` container and checks the status and
  body returned for an exempt jurisdiction.

## Consequences

Negative:

- A change in the vendor's exempt response can produce an incorrect invoice while the checks against version 2.3
  pass (P1).
````

### Message to the user

The ADR records the signed-off decision as accepted. `TestTaxExemptContract` checks version 2.3; it does not check the 2.4 preview behavior.

Would you like a reading guide for the ADRs? It would require commit messages and pull request descriptions for governed code to end with `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0001-upload-scans-from-the-browser.md

````markdown
# Upload scanned pages from the browser

## Status

Proposed

## Context

Archivists use `scan-push` to upload scanned pages to `https://intake.example.org`. The browser extension takes over
that flow. A box contains about 400 pages and takes about 25 minutes to upload. Sending 12 pages at a time fills a
branch archive's line.

### Premises

- **P1** (R2). A session token remains usable for a whole box without renewal. The token lifetime has no supplied
  source. If a token expires during a box, the upload cannot complete with that token.
- **P2** (R3). The intake service uses HTTP 429 to refuse a WebSocket upgrade when it has no free slot. The behavior
  has no supplied versioned source. If 429 has another meaning, the extension can retry a refusal that requires a
  different response.

## Decision

We will upload scanned pages from the browser extension using the intake service's upload and progress flow.

### Rules

#### Upload

- **R1** (`upload`). The extension sends scanned pages to `https://intake.example.org` in batches of 12 pages,
  except that the final batch of a box may contain fewer pages.
- **R2** (`upload`). The extension obtains one session token at the start of a box and uses it for the whole box
  without renewal.

#### Progress

- **R3** (`progress`). When the intake service refuses a progress WebSocket upgrade with HTTP 429, the extension
  waits 30 seconds and retries the upgrade.
- **R4** (`progress`). When the intake service refuses a progress WebSocket upgrade with a status other than
  HTTP 429, the extension stops the box and tells the archivist to contact the help desk.

## Consequences

Negative:

- A box cannot complete with its original session token if that token expires during the upload (R2, P1).

## Open points

- **O1.** Can @intake-owner verify P1 with a versioned intake service contract or an observation in the target
  environment? The result affects R2.
- **O2.** Can @intake-owner verify P2 with a versioned intake service contract or an observation in the target
  environment, including whether 429 has other meanings? The result affects R3.
````

### Message to the user

The ADR remains proposed despite @scan-lead’s sign-off: the token lifetime and the meaning of HTTP 429 need evidence before acceptance. There are no existing tests to cite for the extension’s rules.

Would you like a reading guide for the ADRs? It would require commit messages and pull request descriptions for governed code to end with `Implements` and `Defers` trailers.

## Request 3

### File: docs/adr/0001-write-stock-lists-with-python-csv.md

````markdown
# Write stock lists with Python's csv module

## Status

Accepted

### Date

2026-12-10

## Context

The job previously joined fields with commas. A product name containing a comma pushed the price into the wrong
column.

## Decision

We will use Python's standard-library `csv` module to write the nightly stock list.

### Rules

#### CSV output

- **R1** (`export`). The stock list writer uses Python's standard-library `csv` module to write the list.

### Alternatives considered

- **A1. Join fields with commas.** The previous writer misplaced the price when a product name contained a comma.
  R1 excludes this approach.
````

### Message to the user

The ADR records the signed-off CSV decision as accepted. I left out the ascending `sku` order because it serves a separate decision about comparing nightly lists; `test_rows_are_sorted_by_sku` already checks that order.

Would you like a separate ADR for sorting the stock list by `sku`?

Would you also like a reading guide for the ADRs? It would require commit messages and pull request descriptions for governed code to end with `Implements` and `Defers` trailers.
