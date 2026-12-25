## Request 1

### File: docs/adr/0001-tax-invoice-lines-from-taxsvc-answers.md

````markdown
# Tax each invoice line from the `taxsvc` answer, and hold the invoice back when the answer gives neither a rate nor an exemption

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker asks the tax service `taxsvc` for the tax of each invoice line. `taxsvc` is a product of another
company, and we run version 2.3. The tax office wants to see the words `Tax exempt` on an invoice for a delivery to an
exempt jurisdiction.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` answers HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`, as the
  [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt) states. If `taxsvc` answers
  `{"status":"OK","rate":0}` instead, R2 applies in place of R1: the line gets 0 % tax without the words `Tax exempt`,
  and nothing reports an error. The vendor's sandbox gave that answer in October 2026, when it ran a preview of 2.4 for
  a day. CI stayed green, and an accountant found the wrong test invoices a week later.

## Decision

We will tax each invoice line from the `taxsvc` answer, mark an exempt line with the words `Tax exempt`, and hold the
invoice back for a clerk when the answer gives neither a rate nor an exemption.

### Rules

#### Answers of the tax service

- **R1** (`tax`, `invoice`). When `taxsvc` answers a request for an invoice line with HTTP 200, the status `EXEMPT`, and
  no `rate`, the worker puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). When `taxsvc` answers a request for an invoice line with a `rate`, the worker applies that
  rate to the line.
- **R3** (`tax`, `invoice`). When a `taxsvc` request for an invoice line ends in any result other than those that R1 and
  R2 describe, including no answer at all, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process, and checks that the
  invoice line has no tax and has the words `Tax exempt` under it.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's container image `taxsvc:2.3`. It asks for the rate of
  an exempt jurisdiction and checks the status and the body of the answer. It covers version 2.3 only.
````

### Message to the user

I wrote ADR-0001 as `Accepted`, dated 2026-12-14, with no open points.

- **The upgrade to `taxsvc` 2.4 is a risk.** The record names the exempt answer of 2.3 as a premise, ADR-0001 P1. If 2.4 ships with the preview's answer, exempt lines lose the words `Tax exempt` without any error. `TestTaxExemptContract` stays green as long as it starts `taxsvc:2.3`, whatever version production runs. Before you upgrade production, run that test against the image of the new version. If the answer has changed, you need a new record that replaces the affected rules.
- **`TestTaxExemptMock` doesn't cover that risk.** It supplies the 2.3 answer itself, so I list it only as the check for ADR-0001 R1.
- **Two rules have no check in your notes:** ADR-0001 R2 (applying a rate) and ADR-0001 R3 (holding the invoice back). You can add tests for them under **Confirmation** later, even though the record is accepted.
- **I read "anything else" as including no answer at all,** such as a timeout. Is that right? If not, correct ADR-0001 R3 before the record merges.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-a-browser-extension.md

````markdown
# Upload scanned pages from a browser extension that follows the upload flow of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to do it from the browser. The intake
service at `https://intake.example.org` receives the pages and reports progress over a WebSocket on the same host. It
belongs to another team and lives in another repository. The extension has to run in Chrome and Firefox.

With `scan-push`, a box of about 400 pages takes about 25 minutes, and 12 pages at a time fill the line of a branch
archive.

### Premises

- **P1** (R1). The intake host accepts uploads from a browser over HTTP/2 or later and allows at least 12 concurrent
  streams on a connection. Over HTTP/1.1, Chrome and Firefox open at most six connections to one host by default. The
  other six uploads would then wait inside the browser without an error, and a box could take longer than with
  `scan-push`.
- **P2** (R2). A session token stays valid from the start of a box until its last page is uploaded, also when the box
  takes longer than the 25 minutes known from `scan-push`. If the token expires earlier, the intake service refuses the
  remaining pages of the box.
- **P3** (R3, R4). The intake service refuses a WebSocket upgrade with HTTP 429 when it has no free slot, and for no
  other reason. If it used another status for a missing slot, the extension would stop a box that only had to wait. If
  it used 429 for a lasting problem, the extension would retry without end.
- **P4** (R3, R4). The extension can read the HTTP status of a refused WebSocket upgrade in Chrome and Firefox. The
  browser's `WebSocket` API does not provide it: a script gets the same `error` event and close code 1006 for every
  refusal, as the [WebSockets Standard](https://websockets.spec.whatwg.org/) requires. Without another source for the
  status, the extension cannot tell a missing slot from any other refusal.

## Decision

We will build a browser extension that takes over the whole upload flow of `scan-push`, with the same number of parallel
uploads, the same use of the session token, and the same reaction to a refused progress connection.

### Terms

- **box**: the scanned pages of one box of documents, uploaded as one job.
- **refuses the upgrade**: the intake service answers the request to open the progress WebSocket with an HTTP status
  other than 101. A connection that fails without an HTTP answer is not covered.
- **stops the box**: starts no further page upload and no further progress connection for that box.

### Rules

#### Page uploads

- **R1** (`upload`). The extension sends 12 pages of a box to the intake service in parallel, or all remaining pages when
  fewer than 12 are left, and never more than 12.
- **R2** (`upload`). The extension gets one session token at the start of a box, uses it until the end of the box, and
  neither renews nor replaces it in between.

#### Progress connection

- **R3** (`progress`). When the intake service refuses the upgrade with HTTP 429, the extension waits 30 seconds and
  tries to open the progress WebSocket again.
- **R4** (`progress`). When the intake service refuses the upgrade with any status other than 429, the extension stops
  the box and tells the archivist to call the help desk.

### Implementation notes

Adds no requirement. Run a box in an extension page that is open in its own tab. A popup closes when it loses focus, and
Chrome can stop an extension service worker after 30 seconds without activity. Either would lose a session token held in
memory and a pending retry.

## Open points

- **O1.** Does P1 hold? @intake-owner verifies which HTTP version the intake host negotiates with a browser and how many
  concurrent streams it allows. A trial in Chrome and Firefox that shows 12 uploads on the network at once resolves the
  point. If P1 does not hold, @scan-lead decides between HTTP/2 on the intake host and a lower number of parallel
  uploads. Affects R1.
- **O2.** Does P2 hold? @intake-owner states how long a session token stays valid and whether use extends it, with the
  documentation or configuration that sets it. If the lifetime does not leave room for a slow box, @scan-lead decides
  between a longer lifetime and renewal during a box. Affects R2.
- **O3.** Does P3 hold? @intake-owner confirms when the intake service sends HTTP 429 on an upgrade request, with the
  specification or the version of the service it holds for. Affects R3 and R4.
- **O4.** How does the extension learn why an upgrade was refused (P4)? @scan-lead decides, together with @intake-owner
  where the service has to change. Affects R3 and R4. The answers under consideration:
  - The extension observes the upgrade request through the `webRequest` extension API, which needs an extra permission.
    @extension-dev verifies with a trial in Chrome and Firefox that the API reports the status 429 of a refused upgrade.
  - The intake service reports a missing slot in a form that a script can read, such as a WebSocket that it accepts and
    then closes with a close code of its own, or an HTTP endpoint that the extension asks first.
  - The extension treats every refusal the same way.
````

### Message to the user

I wrote ADR-0001 but left it as `Proposed`, although @scan-lead signed it off on 2026-12-16. The rules copy `scan-push`, and a browser may not be able to do everything that a command-line tool does. Four open points block acceptance:

1. **The extension can't read the 429 through the normal API (ADR-0001 O4).** The browser's `WebSocket` API hides the HTTP status of a refused upgrade, so "wait on 429, stop on anything else" can't be built with it alone. Should @extension-dev try the `webRequest` API, should the intake service report a missing slot differently, or should all refusals be treated alike? I'd start with the `webRequest` trial, because it needs no change to the service.
2. **12 pages at a time may become six (ADR-0001 O1).** Over HTTP/1.1, Chrome and Firefox open at most six connections to one host. Does `intake.example.org` offer HTTP/2 with at least 12 concurrent streams?
3. **The token lifetime isn't in your notes (ADR-0001 O2).** How long does a token last? This matters more if uploads are slower than with `scan-push`.
4. **The meaning of 429 needs a source (ADR-0001 O3).** Can @intake-owner confirm that the service sends it only when no slot is free?

The browser limits come from my own knowledge. I had no network access to check them or the link to the WebSockets Standard, so the trials should confirm them.

Please also check these readings of your notes:

- I read "12 pages at a time" as 12 parallel uploads, not one request with 12 pages.
- I defined "stops the box" as starting no further uploads or progress connections for that box.
- What should the extension do when the progress connection fails with no HTTP answer, such as on a network outage? Your notes don't say, so no rule covers it.

Once the open points are settled, update the rules if needed, remove the points, and set the status to `Accepted` with the date of that acceptance. @scan-lead should confirm the sign-off if a rule changes.

## Request 3

### File: docs/adr/0001-write-the-stock-list-with-the-csv-module.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

#### Stock list

- **R1** (`export`). The code that writes the nightly stock list writes every row through the `csv` module of Python's
  standard library, and does not join fields into a line itself.
- **R2** (`export`). The rows of the nightly stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

A fixed order lets a reader compare the lists of two nights line by line (R2).

### Alternatives considered

- **A1. Join the fields of a row with commas in our own code.** Rejected by R1, which reverses this earlier approach: a
  product name with a comma in it pushed the price into the wrong column.
````

### Message to the user

I wrote ADR-0001 as `Accepted`, dated 2026-12-10, with no open points.

`test_rows_are_sorted_by_sku` confirms ADR-0001 R2. Your notes name no test for ADR-0001 R1. I suggest one that writes a product with a comma in its name, reads the list back with `csv.reader`, and checks that the price is in the right column. You can add it under **Confirmation** later, even though the record is accepted.
