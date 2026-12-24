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
`Tax exempt` on lines delivered to an exempt jurisdiction.

In an October preview of `taxsvc` 2.4, the vendor's sandbox returned `{"status":"OK","rate":0}` for an exempt
jurisdiction. Test invoices showed 0% tax without the required words. CI passed, and the accountant found the problem a
week later.

### Premises

- **P1** (R1, R2). The [`taxsvc` 2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt) specifies an
  HTTP 200 response with `{"status":"EXEMPT"}` and no `rate` for an exempt jurisdiction. If the service instead returns
  a rate for an exempt jurisdiction, R2 applies that rate without the exemption wording.

## Decision

We will build invoice lines from `taxsvc` responses, treating the service's exemption response separately from a rate.

### Rules

#### Invoice tax

- **R1** (`tax`, `invoice`). When `taxsvc` returns HTTP 200 with status `EXEMPT` and no `rate` for an invoice line,
  the worker puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). When a `taxsvc` response contains a `rate`, the worker applies that rate to the invoice
  line.
- **R3** (`tax`, `invoice`). For a `taxsvc` response covered by neither R1 nor R2, the worker holds the invoice for a
  clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` supplies an exemption response from an in-process HTTP server and checks the invoice
  line and its wording.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's `taxsvc:2.3` container and checks the status and
  body returned for an exempt jurisdiction.

## Consequences

Negative:

- A change in the vendor's exemption response can produce an invoice without the required wording even when the
  worker's mock test passes (P1).
````

### Message to the user

The record is accepted based on @invoice-lead’s sign-off. The contract test checks `taxsvc` 2.3; it does not establish that a later version preserves the exemption response.

Would you like a reading guide for the ADRs? It would require changes to governed code to name implemented and deferred rules in both commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-use-one-session-token-per-box.md

````markdown
# Use one session token for each box of scans

## Status

Proposed

## Context

Archivists upload scanned pages to `https://intake.example.org`. A box contains about 400 pages and takes about
25 minutes to upload. `scan-push` obtains one session token at the start of a box and uses it through the upload.

### Premises

- **P1** (R1). A session token issued by the intake service remains valid for the duration of a box upload. The
  supplied notes do not establish the token's validity period. If the token expires before the upload finishes, R1
  leaves the extension using an expired token.

## Decision

We will use one session token for each box uploaded by the browser extension.

### Terms

- **Box upload**: the upload of the scanned pages belonging to one box of documents.

### Rules

#### Session tokens

- **R1** (`upload`). For each box upload, the extension obtains a session token at the start and uses that token
  through the end of the upload without renewing it.

### Justification

Using one token per box follows the session approach used by `scan-push` (R1).

## Consequences

Negative:

- A box upload that outlasts its token cannot continue with a renewed token under R1.

## Open points

- **O1.** Can @intake-owner verify P1 for `https://intake.example.org`, including uploads delayed by retries? An
  intake-service contract or a check against that service establishing the token validity period would resolve this
  point. P1 affects R1.
````

### Message to the user

@scan-lead signed off, but the record remains proposed because the token lifetime is unverified. Please confirm P1 with @intake-owner before accepting it.

The batch size and WebSocket refusal handling have different reasons to change from the token choice. Would you like separate ADRs for those decisions? The WebSocket ADR also needs to establish how the extension can distinguish an HTTP 429 upgrade refusal in Chrome and Firefox.

Would you like a reading guide for the ADRs? It would require changes to governed code to name implemented and deferred rules in both commit messages and pull request descriptions.

## Request 3

### File: docs/adr/0001-write-stock-lists-with-python-csv.md

````markdown
# Write stock lists with Python's CSV module

## Status

Accepted

### Date

2026-12-10

## Context

The job writes a nightly stock list. When it joined fields with commas, a product name containing a comma moved the
price into the wrong column.

## Decision

We will use Python's standard-library `csv` module to write the nightly stock list.

### Rules

#### Stock list output

- **R1** (`export`). The stock list writer uses Python's standard-library `csv` module to write the list.

### Alternatives considered

- **A1. Join fields with commas.** This was replaced after a comma in a product name moved the price into the wrong
  column.
````

### Message to the user

The record is accepted based on @stock-lead’s sign-off. The existing sorting test does not confirm the CSV writer choice.

Sorting by SKU serves a separate purpose and can change independently of the CSV library. Would you like a separate ADR for the row ordering?

Would you like a reading guide for the ADRs? It would require changes to governed code to name implemented and deferred rules in both commit messages and pull request descriptions.
