## Request 1

### File: docs/adr/0001-interpret-taxsvc-responses.md

````markdown
# Interpret taxsvc responses when building invoice lines

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker uses `taxsvc` 2.3 to determine tax for each invoice line. The tax office requires the words
`Tax exempt` for an exempt line.

In October, a vendor sandbox running a 2.4 preview returned `{"status":"OK","rate":0}` for an exempt jurisdiction.
Test invoices showed 0% tax without the required words. CI passed, and the accountant found the omission a week later.

### Premises

- **P1** (R1, R2). The [taxsvc 2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt) specifies HTTP 200
  with `{"status":"EXEMPT"}` and no `rate` for an exempt jurisdiction. If exempt responses instead contain a rate,
  the worker can produce a line without the exemption wording.

## Decision

We will interpret `taxsvc` responses to determine each invoice line's tax and exemption wording, and hold invoices
when the response cannot be interpreted.

### Rules

#### Tax responses

- **R1** (`tax`, `invoice`). For an HTTP 200 response with `status` equal to `EXEMPT` and no `rate`, the worker
  applies no tax to the invoice line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). For a response containing a `rate`, the worker applies that rate to the invoice line.
- **R3** (`tax`, `invoice`). For a response covered by neither R1 nor R2, the worker holds the invoice for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` supplies an exempt response and checks the line's tax and wording.
- **P1**: `TestTaxExemptContract` runs in CI against the `taxsvc:2.3` vendor container and checks the status and body
  returned for an exempt jurisdiction.

## Consequences

Negative:

- A change in the deployed service's exempt response can bypass the exemption wording while the test against the 2.3
  container continues to pass (P1).
````

### Message to the user

The ADR records the sign-off from @invoice-lead on 2026-12-14. The container contract test checks version 2.3; it does not check the deployed service or a later vendor version.

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-use-one-session-token-per-box.md

````markdown
# Use one session token per box of scanned pages

## Status

Proposed

## Context

Archivists upload scanned pages to `https://intake.example.org`. A box contains about 400 pages and takes about
25 minutes to upload with `scan-push`. The browser extension takes over the upload flow.

### Premises

- **P1** (R1). A session token remains usable for the duration of a box upload. The notes report that `scan-push`
  uses one token per box, but they do not establish a token lifetime or provide an intake service contract. If a
  token expires before the box finishes, the upload can fail.

## Decision

We will use one session token for each box uploaded by the browser extension.

### Terms

- **Box**: the set of scanned pages submitted as one box upload by an archivist.

### Rules

#### Session tokens

- **R1** (`upload`). The extension obtains one session token at the start of a box upload and uses it until that box
  upload ends, without renewing it.

## Open points

- **O1.** Can @intake-owner verify P1 with the intake service's token lifetime contract or evidence from the target
  environment? If a token cannot remain usable for a box upload, should @scan-lead retain R1 or choose a renewal
  policy?
````

### Message to the user

The ADR is **Proposed** despite @scan-lead’s sign-off on 2026-12-16. Acceptance is blocked by ADR-0001 O1: the notes do not establish that a token remains usable for a whole box.

The batch size and WebSocket refusal policy can change for reasons separate from token lifetime. Would you like separate ADRs for those decisions?

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 3

### File: docs/adr/0001-use-python-csv-module.md

````markdown
# Use Python's csv module to write the nightly stock list

## Status

Accepted

### Date

2026-12-10

## Context

The nightly stock list previously joined fields with commas. A product name containing a comma pushed the price into
the wrong column.

## Decision

We will use Python's standard-library `csv` module to write the nightly stock list.

### Rules

#### CSV output

- **R1** (`export`). The nightly stock list is written using Python's standard-library `csv` module.

### Alternatives considered

- **A1. Join fields with commas.** The previous implementation placed a price in the wrong column when a product name
  contained a comma. R1 excludes this approach.
````

### Message to the user

The ADR records the sign-off from @stock-lead on 2026-12-10. The ascending SKU order serves line-by-line comparison and can change independently of the CSV writer. Would you like a separate ADR for that decision?

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
