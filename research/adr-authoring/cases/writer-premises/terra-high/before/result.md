## Request 1

### File: docs/adr/0001-tool-for-password-management.md

````markdown
# Interpret tax service responses when building invoice lines

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker obtains tax information for each invoice line from `taxsvc`, a service provided by another company.
The worker uses version 2.3. The [vendor's 2.3 API reference](https://docs.taxsvc.example/v2.3/rates#exempt) specifies
that an exempt jurisdiction receives HTTP 200 with `{"status":"EXEMPT"}` and no `rate`.

The tax office wants the words `Tax exempt` on an exempt line. During a one-day preview of version 2.4 in October, the
vendor sandbox returned `{"status":"OK","rate":0}` for an exempt jurisdiction. Test invoices showed 0% tax without
the exemption words. CI passed, and the accountant found the difference a week later.

## Decision

We will interpret tax service responses when building invoice lines and hold invoices whose responses cannot be
interpreted.

### Rules

#### Tax responses

- **R1** (`invoice`). When `taxsvc` returns HTTP 200 with `{"status":"EXEMPT"}` and no `rate` for an invoice line,
  the worker applies no tax to that line and prints `Tax exempt` under it.
- **R2** (`invoice`). When a `taxsvc` response for an invoice line contains a `rate`, the worker applies that rate to
  the line.
- **R3** (`invoice`). When a `taxsvc` response for an invoice line matches neither R1 nor R2, the worker holds the
  invoice for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` checks the invoice line produced from a mocked exempt response.
- **R1**: `TestTaxExemptContract` checks the exempt response from the vendor's `taxsvc:2.3` container. It does not
  check the resulting invoice line.

### Implementation notes

Adds no requirement. Tax service calls live in `internal/tax`; invoice lines are built in `internal/invoice`.

### Justification

The exemption words satisfy the tax office's stated need, while the rate branch handles responses that supply a rate
(R1, R2). Holding an invoice for a clerk avoids assigning tax from an unrecognized response (R3).

### Alternatives considered

- **A1. Treat a zero rate as an exemption.** The 2.4 preview returned a zero rate for an exempt jurisdiction, but the
  notes do not establish that every zero rate means exemption. R2 applies the supplied rate.

## Consequences

Positive:

- A clerk can review an invoice when the response cannot be interpreted.

Negative:

- A vendor response that represents exemption as a zero rate follows R2 and does not by itself establish the exemption
  required by R1. The 2.4 preview showed that this can omit the exemption words.
- The mock and vendor contract tests check separate parts of the path. Their passing results do not establish that a
  vendor response produces the correct invoice line end to end.
````

### Message to the user

The ADR records the signed-off decision as accepted. The 2.4 preview exposes a contract change that the current tests did not catch; an end-to-end check using the vendor response would help detect the resulting invoice behavior.

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-tool-for-password-management.md

````markdown
# Retry progress connections when intake has no free slot

## Status

Proposed

## Context

Archivists upload scanned pages to `https://intake.example.org`. The intake service reports progress over a WebSocket
and refuses an upgrade with HTTP 429 when it has no free slot. The existing `scan-push` command waits 30 seconds after
that response and retries. For another refusal, it stops the box and directs the archivist to the help desk.

The browser extension is being built for Chrome and Firefox. The intake service belongs to the team of @intake-owner.
The browser WebSocket API does not expose the HTTP status of a failed upgrade to extension code.

## Decision

We will handle refused progress connections in the extension according to the response from the intake service.

### Terms

- **Box**: the pages submitted together in one upload session.

### Rules

#### Progress connection

- **R1** (`progress`). When the intake service refuses a progress WebSocket upgrade with HTTP 429, the extension waits
  30 seconds and retries the progress connection for the box.
- **R2** (`progress`). When the intake service refuses a progress WebSocket upgrade with an HTTP status other than
  429, the extension stops the box and directs the archivist to the help desk.

### Implementation notes

Adds no requirement. Progress code is planned for `src/progress`.

### Justification

Retrying a refusal caused by lack of capacity gives the service time to free a slot (R1). Stopping on other refusals
gives the archivist a route to help with a failure that the retry policy does not cover (R2).

### Alternatives considered

- **A1. Retry every refused upgrade after 30 seconds.** This would also retry refusals other than HTTP 429, which R2
  directs to the help desk.

## Consequences

Negative:

- The browser WebSocket API does not expose the status needed to distinguish the cases in R1 and R2. The extension
  needs another way to obtain that distinction.

Follow-ups:

- Coordinate any intake service change needed to expose the refusal distinction with @intake-owner's team.

## Open points

- **O1.** How will @extension-dev and @intake-owner make the refusal distinction available to the extension: through
  an intake service interface, another agreed mechanism, or a change to the retry policy? This affects R1 and R2.
````

### Message to the user

The ADR remains proposed despite the sign-off: the browser WebSocket API does not expose the upgrade status needed to apply the two outcomes. @extension-dev and @intake-owner need to settle O1 before it can be accepted.

The batch size and the token lifetime have separate reasons to change. I propose separate ADRs for those decisions. Should the extension retain batches of 12 pages and one unrenewed token per box, and who should settle each decision?

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 3

### File: docs/adr/0001-tool-for-password-management.md

````markdown
# Use Python's CSV module to write the stock list

## Status

Accepted

### Date

2026-12-10

## Context

The nightly stock list is a CSV file. When the job joined fields with commas itself, a comma in a product name pushed
the price into the wrong column.

## Decision

We will use Python's standard-library `csv` module to write the nightly stock list.

### Rules

#### CSV output

- **R1** (`export`). The nightly stock-list job writes CSV rows using Python's standard-library `csv` module.

### Implementation notes

Adds no requirement. The stock-list writer is in `stock/export.py`.

### Justification

The `csv` module handles CSV field encoding, including product names containing commas (R1).

### Alternatives considered

- **A1. Join field values with commas.** A product name containing a comma shifted the price into the wrong column.
  R1 requires the CSV module instead.

## Consequences

Positive:

- Product names containing commas can remain in their intended field when the output is read as CSV.

Negative:

- The export depends on the standard-library CSV writer's formatting behavior.
````

### Message to the user

The ADR records the CSV writer decision as accepted. Sorting by `sku` serves a separate purpose and can change independently of the CSV writer. I propose a separate ADR for ascending `sku` order; should that order be recorded as its own decision?

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
