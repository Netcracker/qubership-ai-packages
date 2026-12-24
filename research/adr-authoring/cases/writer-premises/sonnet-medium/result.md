## Request 1

### File: docs/adr/0001-tax-exempt-invoice-lines.md

````markdown
# Mark an invoice line as tax exempt on an explicit exempt answer and hold the invoice on an unrecognized one

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker asks the tax service `taxsvc`, a product of another company, for the tax of each invoice line. We run
`taxsvc` 2.3. The tax office wants an exempt line to say that it is exempt.

In October, the vendor's sandbox ran a preview of `taxsvc` 2.4 for a day. For an exempt jurisdiction, it answered
`{"status":"OK","rate":0}`. Our test invoices got a line with 0 % tax and without the words `Tax exempt`. CI passed, and
only the accountant saw the problem, a week later.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 answers HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`
  ([API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt)). If a version answers with a `rate` of 0
  instead, as the 2.4 preview did, R2 applies: the line gets 0 % tax and no `Tax exempt` words.

## Decision

We will treat a line as tax exempt only when `taxsvc` says so explicitly, apply a rate when it returns one, and hold the
invoice for a clerk in every other case.

### Terms

- **exempt answer**: an HTTP 200 answer from `taxsvc` with the body `{"status":"EXEMPT"}` and no `rate`.

### Rules

#### Tax of an invoice line

- **R1** (`invoice`). On an exempt answer, the invoice worker puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`invoice`). On an answer from `taxsvc` with a `rate`, the invoice worker applies that rate to the line.
- **R3** (`invoice`). On any outcome of a `taxsvc` request other than an exempt answer or an answer with a `rate`, the
  invoice worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` starts an HTTP server in the test process that answers `{"status":"EXEMPT"}`. It checks
  that the invoice line has no tax and has the words `Tax exempt` under it.
- **P1**: `TestTaxExemptContract` runs in CI. It starts the vendor's container image `taxsvc:2.3`, asks for the rate of
  an exempt jurisdiction, and checks the status and the body of the answer.

### Justification

The words on an exempt line are there for the tax office (R1). Holding an invoice on an unrecognized outcome keeps the
worker from guessing its tax (R3).

## Consequences

Negative:

- `TestTaxExemptContract` checks P1 for `taxsvc:2.3` only. It can pass while another deployed version answers
  differently, so an upgrade of `taxsvc` needs this test run against the new version.
````

### Message to the user

I wrote the record as `Accepted`, dated 2026-12-14.

- **The exempt answer is recorded as a premise (ADR-0001 P1).** `TestTaxExemptContract` checks it against the vendor's image. `TestTaxExemptMock` only confirms how the worker handles that answer (ADR-0001 R1).
- **Upgrades are the weak spot.** The contract test names `taxsvc:2.3`, and your notes don't show anything that ties that tag to the version you run. Change both together. If a new version answers differently, the change to the rules needs a new ADR.
- **No answer at all** (such as a timeout) is covered by ADR-0001 R3, which is how I read "on anything else".
- **Missing checks:** your notes name no test for ADR-0001 R2 or ADR-0001 R3.

## Request 2

### File: docs/adr/0001-browser-extension-upload-flow.md

````markdown
# Upload scanned pages from the browser extension with the transfer behavior of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to do it from the browser. The browser
extension takes over the whole flow. The intake service lives in another repository and belongs to the team of
@intake-owner. It reports progress over a WebSocket.

`scan-push` sends 12 pages at a time, which fills the line of a branch archive. A box of documents is about 400 pages and
takes about 25 minutes.

Two browser behaviors differ from what a command-line tool gets:

- Chrome and Firefox open at most six HTTP/1.1 connections to one host
  ([Chrome network reference](https://developer.chrome.com/docs/devtools/network/reference)). HTTP/2 carries many
  requests on one connection.
- The `WebSocket` API does not show a script why a connection failed, including the HTTP status of a refused upgrade
  ([WebSockets Standard](https://websockets.spec.whatwg.org/)).

### Premises

- **P1** (R2). `https://intake.example.org`, as a branch archive reaches it, serves page uploads over HTTP/2 or later.
  Over HTTP/1.1, the browser sends six pages and queues the rest, so R2 is not met on the network.
- **P2** (R3). A session token stays valid for as long as the extension takes to upload a box. If it expires earlier,
  the rest of the box is rejected.
- **P3** (R4, R5). The intake service refuses the WebSocket upgrade with HTTP 429 when it has no free slot. If it uses
  another status for that case, R5 stops a box that only had to wait.
- **P4** (R4, R5). The extension can read the HTTP status of a refused WebSocket upgrade in Chrome and Firefox. The
  `WebSocket` API does not provide it. Without another way to read it, the extension cannot tell the case of R4 from the
  case of R5.

## Decision

We will have the browser extension upload a box the way `scan-push` does: the same concurrency, one session token per
box, and the same reaction to a refused progress connection.

### Terms

- **box**: the pages of one box of documents that an archivist uploads together.
- **refused upgrade**: an HTTP response from the intake service that rejects the WebSocket upgrade for progress.

### Rules

#### Upload

- **R1** (`upload`, `progress`). The extension sends every request of the upload flow to `https://intake.example.org` and
  to no other host.
- **R2** (`upload`). While at least 12 pages of a box remain unfinished, the extension has 12 page uploads in progress.
- **R3** (`upload`). The extension gets one session token at the start of a box and uses it until the box ends, without
  renewing it.

#### Progress

- **R4** (`progress`). On a refused upgrade with HTTP 429, the extension waits 30 seconds and tries again.
- **R5** (`progress`). On a refused upgrade with any status other than 429, the extension stops the box and tells the
  archivist to call the help desk.

### Implementation notes

Adds no requirement. A popup closes when it loses focus, and its scripts stop with it. Run the transfer in a context that
lasts for the whole box, such as an extension page in its own tab.

For P4, try the `webRequest` API first. Chrome
[documents that it observes the WebSocket handshake](https://developer.chrome.com/docs/extensions/reference/api/webRequest).
Check in both browsers that it reports the status of a refused upgrade.

### Justification

12 concurrent uploads fill the line of a branch archive (R2).

## Consequences

Negative:

- The upload behavior exists in both `scan-push` and the extension, so a change on the intake side can require a change
  in both.
- A box that outlasts its session token cannot finish with that token (R3).

## Open points

- **O1.** How does the extension handle the fact that the `WebSocket` API hides the status (P4; affects R4 and R5)?
  Answers under consideration: read the status through `webRequest`, if Chrome and Firefox both report it; have the
  intake service accept the upgrade and close with a distinct close code when it has no free slot; or react to every
  failed connection in the same way. @scan-lead decides, with @intake-owner for a change to the service.
  @extension-dev verifies what each browser reports.
- **O2.** Does `https://intake.example.org` serve page uploads over HTTP/2 or later from a branch archive (P1; affects
  R2)? @extension-dev verifies this with the protocol shown in each browser's network tools.
- **O3.** How long does a session token stay valid, and is that long enough for a box in the extension (P2; affects R3)?
  @intake-owner provides the lifetime from the service's documentation or configuration.
- **O4.** Where is the HTTP 429 refusal documented or observed (P3; affects R4 and R5)? @intake-owner provides the API
  documentation, or a recorded observation that names the service version or environment.
````

### Message to the user

I kept the record `Proposed`, not `Accepted`, despite @scan-lead's sign-off: four points that the design depends on are unverified.

**The most serious one: "do what `scan-push` does on 429" may not be possible in a browser.** The `WebSocket` API doesn't reveal the status of a refused upgrade, so a 429 looks like any other failure. `webRequest` may provide it, but that needs testing in both Chrome and Firefox (ADR-0001 O1).

Questions to close before acceptance:

1. **ADR-0001 O1:** Can @extension-dev test whether `webRequest` reports the 429 in both browsers? If it doesn't, do you want @intake-owner to change the service, or the extension to treat all failures alike?
2. **ADR-0001 O2:** Does the intake host use HTTP/2? Over HTTP/1.1, the browser sends only 6 pages at once, not 12.
3. **ADR-0001 O3:** How long is a session token valid? A slower box in the browser needs more than 25 minutes.
4. **ADR-0001 O4:** Can @intake-owner point to documentation or a recorded observation of the 429?

I read "12 pages at a time" as 12 uploads in progress at once. If it means 12 pages in one request, ADR-0001 R2 needs rewording, and ADR-0001 P1 and ADR-0001 O2 go away.

Once these are settled, update the rules to match the answers, set the status to `Accepted`, and add the acceptance date.

## Request 3

### File: docs/adr/0001-nightly-stock-list-format.md

````markdown
# Write the nightly stock list with the `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes the stock list every night, and the lists of two nights are compared line by line. The code used to
join the fields with commas itself. A product name with a comma in it then pushed the price into the wrong column.

The [`csv` module](https://docs.python.org/3/library/csv.html) of the standard library, with its default quoting, quotes
a field that contains the delimiter.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

#### Stock list

- **R1** (`export`). The job writes every line of the stock list with the `csv` module of the standard library, and does
  not join fields into a line itself.
- **R2** (`export`). The rows of the stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

A stable row order lets the lists of two nights be compared line by line (R2).

### Alternatives considered

- **A1. Join the fields with commas in the job's own code.** This reverses the earlier approach: a comma in a product
  name shifted the price into the wrong column. Rejected by R1.
````

### Message to the user

I wrote the record as `Accepted`, dated 2026-12-10.

Your notes name no test for ADR-0001 R1. A test that exports a product with a comma in its name and reads the row back with `csv.reader` would cover the failure you described.
