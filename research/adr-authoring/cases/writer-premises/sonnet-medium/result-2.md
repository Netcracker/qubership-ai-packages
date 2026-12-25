## Request 1

### File: docs/adr/0001-mark-invoice-lines-tax-exempt-only-on-exempt-answer.md

````markdown
# Mark an invoice line as tax exempt only on the `EXEMPT` answer of `taxsvc`

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests the tax of each invoice line from `taxsvc`, a product of another company. We run `taxsvc`
2.3.

In October 2026, the vendor's sandbox ran a preview of 2.4 for a day. For an exempt jurisdiction, the preview returned
`{"status":"OK","rate":0}`. Our test invoices got a line with 0 % tax and without the words `Tax exempt`. CI passed, and
the accountant found the problem a week later.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`
  ([API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt)). If `taxsvc` returns a `rate` of 0 instead,
  as the 2.4 preview did, the worker applies it under R2, and the line shows 0 % tax without the words that R1 prints.

## Decision

We will treat an invoice line as tax exempt only when `taxsvc` returns its `EXEMPT` answer, and we will hold the invoice
for a clerk when the worker can use neither an exemption nor a rate.

### Terms

- **exempt answer**: a `taxsvc` response with HTTP status 200, `status` equal to `EXEMPT` in the body, and no `rate`.
- **rate answer**: a `taxsvc` response with a `rate` in the body.

### Rules

#### Tax of an invoice line

- **R1** (`tax`, `invoice`). On an exempt answer for an invoice line, the worker puts no tax on the line and prints
  `Tax exempt` under it.
- **R2** (`tax`, `invoice`). On a rate answer for an invoice line, the worker applies the rate to the line.
- **R3** (`tax`, `invoice`). On any outcome of a tax request other than an exempt answer or a rate answer, the worker
  holds the invoice for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from a test server and checks that the invoice line has no tax
  and has the words `Tax exempt` under it.
- **P1**: `TestTaxExemptContract`, which runs in CI, starts the vendor's image `taxsvc:2.3`, requests the rate of an
  exempt jurisdiction, and checks the status and the body of the response.

### Implementation notes

Adds no requirement. When you upgrade `taxsvc`, change the image in `TestTaxExemptContract` to the new version before
the upgrade, so that the test checks P1 against the version you are about to run.

### Justification

The tax office wants to see the words `Tax exempt` on an exempt line (R1).

## Consequences

Negative:

- An invoice with an unexpected response waits for a clerk (R3).
- `TestTaxExemptContract` checks `taxsvc` 2.3 only. It keeps passing if a later version changes the response for an
  exempt jurisdiction.
````

### Message to the user

I recorded this as accepted on 2026-12-14.

The main remaining risk is a repeat of October. `TestTaxExemptContract` is pinned to `taxsvc:2.3`, and your notes mention nothing that ties that tag to the version you deploy. An upgrade that leaves the tag unchanged would pass CI. The implementation note in the record recommends changing the tag first, but it isn't binding.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-browser-extension.md

````markdown
# Upload scanned pages from a browser extension that follows the behavior of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with our command-line tool `scan-push` and want to do it from the browser. The extension,
for Chrome and Firefox, takes over the whole flow. A box of documents is about 400 pages and takes `scan-push` about 25
minutes to upload.

The intake service lives in another repository and belongs to the team of @intake-owner. It reports progress over a
WebSocket.

The browser's `WebSocket` API does not give a script the HTTP status of a failed upgrade
([WebSockets Standard](https://websockets.spec.whatwg.org/)). `scan-push` relies on that status.

### Premises

- **P1** (R2). The connection to `intake.example.org` lets one browser send 12 pages at once. Over HTTP/1.1, Chrome and
  Firefox open
  [at most 6 connections to one host](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x),
  so only 6 of the 12 uploads that R2 starts would be sent at once.
- **P2** (R3). A session token stays valid until the extension finishes uploading the box. If it expires earlier, the
  intake service rejects the rest of the box.
- **P3** (R4). When the intake service has no free slot, it refuses the WebSocket upgrade with HTTP 429. If it uses
  another status, R4 stops the box and sends the archivist to the help desk.

## Decision

We will build a browser extension that runs the whole upload flow against one host, `intake.example.org`, and that
follows `scan-push` in how many pages it sends at once, how it uses session tokens, and how it handles a refused progress
connection.

### Terms

- **refused upgrade**: an HTTP response with a status other than 101 to the request that opens the progress WebSocket.

### Rules

#### Upload

- **R1** (`upload`, `progress`). The extension sends the requests of the upload flow to `intake.example.org`, over HTTPS
  or secure WebSocket, and to no other host.
- **R2** (`upload`). The extension uploads 12 pages of a box at a time, and fewer only when fewer than 12 pages are left.
- **R3** (`upload`, `progress`). The extension gets one session token at the start of a box, uses it to the end of that
  box, and does not renew it in between.

#### Progress

- **R4** (`progress`). On a refused upgrade with status 429, the extension waits 30 seconds and tries again. On a refused
  upgrade with any other status, it stops the box and tells the archivist to call the help desk.

### Justification

Sending 12 pages at a time fills the line of a branch archive (R2).

## Open points

- **O1.** How does the extension meet R4 when the `WebSocket` API hides the status? Options: read the status through the
  browser's `webRequest` API, if a trial shows that Chrome and Firefox both report it for a refused upgrade; have the
  intake service report a full queue in a way a script can read, such as a WebSocket close code after it accepts the
  upgrade; or change R4 to handle every failed upgrade the same way. @scan-lead decides, with @intake-owner for a service
  change. Affects R4 and P3.
- **O2.** Does `intake.example.org` serve browsers over HTTP/2 or HTTP/3 (P1)? @intake-owner verifies it, and the
  protocol that both browsers negotiate with the host resolves it. If the host serves only HTTP/1.1, the options are to
  enable HTTP/2 or to change R2. Affects R2.
- **O3.** How long is a session token valid (P2)? @intake-owner verifies it, and the service's documented or configured
  lifetime resolves it. Compare it with the time the extension takes for a box, which can exceed 25 minutes if fewer than
  12 pages are sent at once. Affects R3.
- **O4.** Does the intake service refuse the upgrade with HTTP 429 when it has no free slot (P3)? @intake-owner verifies
  it, and the service's API documentation or a recorded response, with the service version or environment, resolves it.
  Affects R4.
````

### Message to the user

I left this record as **Proposed**, not accepted, because it has open points. The most serious one may change the design.

- **ADR-0001 R4 may not be buildable as written (ADR-0001 O1).** A browser script using `WebSocket` can't tell a 429 from any other failed upgrade. Copying `scan-push` needs another way to read the status, or a change to the intake service.
- **12 pages at a time may become 6 (ADR-0001 O2).** This happens if the host serves only HTTP/1.1.
- **The token lifetime and the 429 response need a source (ADR-0001 O3 and ADR-0001 O4).** Your notes describe how `scan-push` behaves, but give no lifetime and no versioned source for the response.

The browser limitations come from my own knowledge of the platforms. I had no network access to check the two linked pages.

Questions for you:

1. Can @intake-owner answer ADR-0001 O2, ADR-0001 O3, and ADR-0001 O4?
2. Which option does @scan-lead choose for ADR-0001 O1?

Once these are closed, I can mark the record accepted. It can keep 2026-12-16 as its date if the rules don't change and @scan-lead agrees. If they change, it needs a new sign-off.

Also ask @intake-owner whether the service accepts requests from an extension's origin, which `scan-push` never had to send.

## Request 3

### File: docs/adr/0001-write-stock-list-with-csv-module-sorted-by-sku.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes the nightly stock list in `stock/export.py`. The code used to join the fields with commas itself, and
a product name with a comma in it pushed the price into the wrong column.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

#### Stock list

- **R1** (`stock`). The job writes the rows of the nightly stock list with the `csv` module of Python's standard library.
- **R2** (`stock`). The job sorts the rows of the nightly stock list by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

A stable row order lets two nights be compared line by line (R2).

### Alternatives considered

- **A1. Join the fields with commas in our own code.** This record reverses that earlier approach: a comma in a product
  name shifted the price into the wrong column. Rejected by R1.
````

### Message to the user

I recorded this as accepted on 2026-12-10.

Your notes and repository facts name no test for ADR-0001 R1. A test that exports a product name containing a comma, reads the file back, and checks the price column would guard against the original bug.
