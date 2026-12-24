## Request 1

### File: docs/adr/0001-handle-taxsvc-answers-per-invoice-line.md

````markdown
# Mark a line `Tax exempt` on an exempt answer from `taxsvc`, and hold back invoices on unrecognized answers

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker asks `taxsvc`, a tax service from another company, for the tax of each invoice line. We run `taxsvc`
2.3. The tax office wants to see the words `Tax exempt` under a line that is exempt.

In October, the vendor's sandbox ran a preview of `taxsvc` 2.4 for a day. For an exempt jurisdiction, it answered
`{"status":"OK","rate":0}`. Our test invoices got a line with 0% tax and without the words. CI was green, and the
accountant found the problem a week later.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` answers HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`
  ([API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt)). If `taxsvc` answers with a `rate` of 0
  instead, R2 applies it, and the line lacks the words `Tax exempt`.

## Decision

We will treat a line as exempt only on an exempt answer from `taxsvc`, apply the rate of a rated answer, and leave every
other case to a clerk.

### Terms

- **exempt answer**: an HTTP 200 response from `taxsvc` whose body has the `status` `EXEMPT` and no `rate`.
- **rated answer**: a response from `taxsvc` whose body has a `rate`.

### Rules

#### Tax on an invoice line

- **R1** (`tax`, `invoice`). On an exempt answer for an invoice line, the worker puts no tax on the line and prints
  `Tax exempt` under it.
- **R2** (`tax`, `invoice`). On a rated answer for an invoice line, the worker applies the `rate` to the line.
- **R3** (`tax`, `invoice`). When a request for the tax of an invoice line ends in neither an exempt answer nor a rated
  answer, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process. It checks that the
  invoice line has no tax and has the words `Tax exempt` under it.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's container image `taxsvc:2.3`. It asks for the rate of
  an exempt jurisdiction and checks the status and the body of the answer.

### Implementation notes

Adds no requirement. When you upgrade `taxsvc`, move `TestTaxExemptContract` to the image of the new version before the
new version goes into use. A test that stays on `taxsvc:2.3` says nothing about a later version.
````

### Message to the user

I wrote the record as `Accepted`, dated 2026-12-14.

- **Upgrades:** `TestTaxExemptContract` checks only the `taxsvc:2.3` image. It stays green if the `taxsvc` you run moves to another version and the image tag doesn't.
- **A rate of 0:** ADR-0001 R2 still applies a `rate` of 0, so an answer like the one from the 2.4 preview would again produce a line without the words. Holding a rate of 0 for a clerk would be a new decision, so I did not add it.
- **Missing checks:** your notes name no test for ADR-0001 R2 or ADR-0001 R3, so **Confirmation** lists none for them.
- **Source:** I had no network access, so the API reference link is cited from your notes and I did not open it.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-a-browser-extension.md

````markdown
# Upload scanned pages from a browser extension that keeps the upload behavior of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to do it from the browser. The extension
runs in Chrome and Firefox.

`scan-push` sends 12 pages at a time, which fills the line of a branch archive. A box of documents is about 400 pages and
takes about 25 minutes. The intake service reports progress over a WebSocket. It lives in another repository and belongs
to the team of @intake-owner.

### Premises

- **P1** (R3). The intake service accepts a session token for as long as a box takes, about 25 minutes. Source:
  `scan-push` uses one token for a whole box. If the token expires sooner, or a box takes longer than the token lasts,
  the rest of the box fails to upload.
- **P2** (R4, R5). The intake service refuses the WebSocket upgrade with HTTP 429 when it has no free slot. Source:
  `scan-push` relies on this response. If the service signals a full queue another way, R5 stops the box.
- **P3** (R4, R5). The extension can read the HTTP status of a refused WebSocket upgrade in Chrome and Firefox. This is
  not verified. The `WebSocket` API does not expose the status to scripts
  ([WebSockets Standard](https://websockets.spec.whatwg.org/)), so the extension needs another way to read it. Without
  one, it cannot tell HTTP 429 from any other refusal.
- **P4** (R2). The browser can transfer 12 pages to `https://intake.example.org` at once. This is not verified. Over
  HTTP/1.1, Chrome and Firefox by default open at most 6 connections to one host, so only 6 pages are in transfer.
  HTTP/2 and HTTP/3 carry more requests on one connection.

## Decision

We will build a browser extension that takes over the whole upload flow and keeps the concurrency, session token, and
refusal handling of `scan-push`.

### Terms

- **box**: the scanned pages of one box of documents, uploaded as one unit.
- **page in transfer**: a page whose data the browser is sending. A page queued in the browser is not in transfer.
- **refused upgrade**: a WebSocket upgrade request for progress that the intake service answers without upgrading the
  connection.

### Rules

#### Upload

- **R1** (`upload`, `progress`). The extension sends every request of the upload flow to `https://intake.example.org` and
  to no other host.
- **R2** (`upload`). While at least 12 pages of a box remain to be sent, the extension has 12 pages in transfer.
- **R3** (`upload`). The extension gets one session token at the start of each box, uses it to the end of that box, and
  does not renew it in between.

#### Progress

- **R4** (`progress`). On a refused upgrade with HTTP 429, the extension waits 30 seconds and tries the upgrade again.
- **R5** (`progress`, `upload`). On a refused upgrade with any status other than HTTP 429, the extension stops the box
  and tells the archivist to call the help desk.

### Implementation notes

Adds no requirement.

- A popup closes when the archivist clicks elsewhere. Run the upload in a context that lasts as long as the box, such as
  an extension page in its own tab.
- To verify P3, try the `webRequest` API on a handshake that is refused with HTTP 429, in both Chrome and Firefox.

## Open points

- **O1.** Can the extension read the status of a refused upgrade in both browsers (P3)? @extension-dev verifies it with a
  trial in Chrome and Firefox against an upgrade refused with HTTP 429. Answers under consideration: it can, and R4 and
  R5 stand; or it cannot, and @scan-lead decides with @intake-owner between another signal from the intake service for a
  full queue and one handling for every refusal. Affects R4 and R5.
- **O2.** Does `https://intake.example.org` accept page uploads over HTTP/2 or HTTP/3 (P4)? @intake-owner verifies it
  with the protocol that Chrome and Firefox negotiate for a page upload. Answers under consideration: it does, and R2
  stands; or it does not, and @scan-lead decides with @intake-owner between enabling HTTP/2 and accepting fewer pages in
  transfer. Affects R2.
````

### Message to the user

I left the record as `Proposed`, not `Accepted`, because two things it depends on are unverified. Both come from moving `scan-push` behavior into a browser:

1. **HTTP 429 (ADR-0001 O1):** a browser's `WebSocket` API doesn't give scripts the status of a refused upgrade. With that API alone, the extension can't implement both ADR-0001 R4 and ADR-0001 R5. `webRequest` may expose the status, but it needs a trial in Chrome and Firefox.
2. **12 pages at a time (ADR-0001 O2):** over HTTP/1.1, the browser transfers only 6 pages to one host at once. A box could then take well over 25 minutes, which also puts the single session token at risk.

@extension-dev can run the first check, and @intake-owner can answer the second. If both come out well, record the results as the sources of ADR-0001 P3 and ADR-0001 P4, remove the open points, and set the status to `Accepted`. The date would be 2026-12-16 if @scan-lead's sign-off still stands. If either answer changes a rule, @scan-lead should sign off again.

It is also worth asking @intake-owner how long a session token lasts. The only evidence in ADR-0001 P1 is that `scan-push` uses one token per box.

## Request 3

### File: docs/adr/0001-write-the-stock-list-with-the-csv-module.md

````markdown
# Write the nightly stock list with the `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes a stock list every night as comma-separated values. A field, such as a product name, can contain a
comma. The [`csv` module](https://docs.python.org/3/library/csv.html) of the standard library quotes such a field by
default.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

#### Stock list

- **R1** (`export`). The job writes the rows of the stock list with the `csv` module of Python's standard library.
- **R2** (`export`). The rows of the stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

A fixed order lets two nights' lists be compared line by line (R2).

### Alternatives considered

- **A1. Join the fields with commas in the job's own code.** This is the earlier approach, which this record reverses. A
  product name with a comma in it pushed the price into the wrong column. Rejected by R1.
````

### Message to the user

I wrote the record as `Accepted`, dated 2026-12-10.

Your notes name no test for ADR-0001 R1. A test that exports a product name containing a comma, reads the list back with `csv.reader`, and checks that the price is in its column would cover the failure you described.
