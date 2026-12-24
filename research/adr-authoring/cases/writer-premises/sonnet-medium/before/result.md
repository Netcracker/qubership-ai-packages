## Request 1

### File: docs/adr/0001-tax-invoice-lines-from-the-taxsvc-response.md

````markdown
# Tax each invoice line from the `taxsvc` response, and hold the invoice for a clerk on an unrecognized one

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests the tax of each invoice line from `taxsvc`, a product of another company. We run `taxsvc`
2.3. The calls are in `internal/tax`, and the invoice lines are built in `internal/invoice`.

For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with the body `{"status":"EXEMPT"}` and no
`rate`, as the [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt) describes. The tax office
wants to see that a line is exempt stated in words.

In October 2026, the vendor's sandbox ran a preview of 2.4 for a day. For an exempt jurisdiction, it returned
`{"status":"OK","rate":0}`. Our test invoices got a line with 0% tax and without the words `Tax exempt`. CI passed, and
only the accountant noticed the missing words, a week later.

## Decision

We will tax each invoice line according to the `taxsvc` response: exempt, at the returned rate, or, for any other
outcome, not at all until a clerk has looked at the invoice.

### Terms

- **exempt response**: an HTTP 200 response from `taxsvc` whose body has `"status":"EXEMPT"` and no `rate`.

### Rules

#### Response handling

- **R1** (`tax`, `invoice`). On an exempt response, the invoice worker puts no tax on the invoice line and prints
  `Tax exempt` under that line.
- **R2** (`tax`, `invoice`). On a `taxsvc` response that has a `rate`, including a rate of `0`, the invoice worker
  applies that rate to the invoice line.
- **R3** (`tax`, `invoice`). When a request for the tax of an invoice line ends in anything other than an exempt response
  or a response that has a `rate`, the invoice worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` starts an HTTP server in the test process that returns `{"status":"EXEMPT"}`, and checks
  that the invoice line has no tax and has `Tax exempt` under it. `TestTaxExemptContract` runs in CI against the
  vendor's container image `taxsvc:2.3` and checks the status and body returned for an exempt jurisdiction. The first
  test covers the worker's behavior. The second shows that the 2.3 image sends the response that R1 depends on.

### Justification

The tax office wants to see the words on an exempt line (R1).

## Consequences

Negative:

- R1 depends on how `taxsvc` 2.3 reports an exemption. A version that reports it as the 2.4 preview did gets 0% tax and
  no `Tax exempt` (R2), and the invoice is not held back. `TestTaxExemptMock` still passes in that case, and
  `TestTaxExemptContract` tests only the image version that it names.
````

### Message to the user

I marked the record `Accepted`, dated 2026-12-14. It has no "Alternatives considered" section because your notes name none.

One gap to check: nothing in your notes ties the `taxsvc:2.3` tag in `TestTaxExemptContract` to the version you run. If production moves to 2.4 and the tag stays, CI can pass while exempt invoices lose the words. Do you want a rule that the tag must match the deployed version? Since this record is accepted, that rule would go into a new record once this one merges. Before then, you can still add it here if @invoice-lead approves the change.

## Request 2

### File: docs/adr/0001-upload-scanned-boxes-from-a-browser-extension.md

````markdown
# Upload scanned boxes from a browser extension that follows the upload behavior of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to upload them from the browser. This
repository holds a browser extension in TypeScript for Chrome and Firefox. The intake service at
`https://intake.example.org` receives the uploads. It lives in another repository and belongs to the team of
@intake-owner.

A box of documents is about 400 pages and takes `scan-push` about 25 minutes. `scan-push` sends 12 pages at a time,
which fills the line of a branch archive, and uses one session token for the whole box.

The intake service reports progress over a WebSocket. When it has no free slot, it refuses the WebSocket upgrade with
HTTP 429.

## Decision

We will build a browser extension that takes over the whole upload flow and handles concurrency, session tokens, and
refused connections as `scan-push` does.

### Terms

- **box**: one box of documents, uploaded as one unit.
- **refusal**: a failure of the intake service to accept the WebSocket upgrade.

### Rules

#### Upload

- **R1** (`upload`). While at least 12 pages of a box remain to be sent, the extension transfers 12 of them at the same
  time.
- **R2** (`upload`). The extension gets one session token at the start of a box and uses it until the end of that box,
  without renewing it.
- **R3** (`upload`, `progress`). The extension sends its requests to `https://intake.example.org` and to no other host.

#### Refused progress connections

- **R4** (`progress`, `upload`). On a refusal with HTTP 429, the extension waits 30 seconds and tries again. On any other
  refusal, it stops the box and tells the archivist to call the help desk.

### Implementation notes

Adds no requirement. An extension popup closes when it loses focus, which ends any script running in it. Run the upload
of a box outside the popup, for example in an extension page opened in a tab.

### Justification

Twelve pages at a time fill the line of a branch archive (R1). `scan-push` already uses one token for a box of about 25
minutes (R2). Following `scan-push` for refusals gives archivists the same retry and help desk behavior in both tools
(R4).

## Consequences

Negative:

- The extension does not renew a token, so a box that outlasts its token cannot finish with it (R2).

## Open points

- **O1.** How does the extension learn that a refusal was HTTP 429? The browser `WebSocket` API does not expose the HTTP
  status of a failed upgrade to scripts. The answers under consideration:
  - Read the status through the extension `webRequest` API, after a test shows that both Chrome and Firefox report it.
  - Change the intake service to accept the upgrade and then close the WebSocket with a close code that means "no free
    slot". R4 and the term **refusal** would change.
  - Retry every failed upgrade, and change R4 to say when the box stops.

  @scan-lead decides, with @intake-owner for any change to the intake service. Affects R4.
- **O2.** Does `https://intake.example.org` serve HTTP/2 or HTTP/3 to browsers? Over HTTP/1.1, Chrome and Firefox open
  at most six connections to a host for ordinary requests, so only six page uploads would be in transfer. The answers
  under consideration: the service already serves HTTP/2 or HTTP/3, the service enables it, or R1 drops to six pages. At
  six pages, a box can take longer, and its token must last that long. @scan-lead and @intake-owner decide. Affects R1
  and R2.
````

### Message to the user

I left the record `Proposed` rather than `Accepted`, because two browser limits may stop the extension from doing what `scan-push` does. An accepted record can't have its rules edited after it merges.

- **HTTP 429 (ADR-0001 O1):** a script using the browser `WebSocket` API can't tell a 429 from any other refused upgrade. ADR-0001 R4 can't be built with that API alone.
- **12 pages at a time (ADR-0001 O2):** if the intake service only speaks HTTP/1.1, the browser sends six uploads at a time.

Both points come from my knowledge of browser behavior; I couldn't test them or look them up here. Could you ask @intake-owner which HTTP version the service uses, and decide with @scan-lead how to detect a 429? Once both are settled, I can update the rules and mark the record `Accepted`. If @scan-lead's 2026-12-16 sign-off doesn't cover a changed rule, it needs a new one.

Also check how `scan-push` sends its token on the WebSocket upgrade. If it uses a header such as `Authorization`, the browser `WebSocket` API can't set it.

## Request 3

### File: docs/adr/0001-write-the-stock-list-with-the-csv-module.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes the nightly stock list in `stock/export.py`. The code used to join the fields with commas itself, and
a product name that contained a comma pushed the price into the wrong column.

With its default settings, a writer from the standard library's
[`csv` module](https://docs.python.org/3/library/csv.html) quotes a field that contains the delimiter.

People compare the lists of two nights line by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows in `sku` order.

### Rules

#### Stock list

- **R1** (`export`). The job writes the nightly stock list with the `csv` module of Python's standard library.
- **R2** (`export`). The product rows of the nightly stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

The `csv` module handles a comma inside a field, which the hand-written join did not (R1). A fixed row order lets two
nights be compared line by line (R2).

### Alternatives considered

- **A1. Join the fields with commas in our own code, such as with `",".join(...)`.** This was the earlier implementation,
  and a comma in a product name moved the price into the wrong column. Rejected by R1.

## Consequences

Negative:

- A field that contains a comma is quoted, so a program that reads the list by splitting each line on commas reads that
  row wrong. Read the list with a CSV parser.
````

### Message to the user

I marked the record `Accepted`, dated 2026-12-10. The sorting rule (ADR-0001 R2) has an existing test. No test you mentioned covers the use of the `csv` module (ADR-0001 R1), so a reviewer has to check it in the diff.
