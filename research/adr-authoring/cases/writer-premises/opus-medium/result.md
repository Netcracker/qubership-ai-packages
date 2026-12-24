## Request 1

### File: docs/adr/0001-invoice-line-tax-from-taxsvc-answer.md

````markdown
# Set the tax of an invoice line from the `taxsvc` answer, and hold the invoice when the answer is neither exempt nor a rate

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker asks the tax service `taxsvc`, a product of another company, for the tax of each invoice line. We run
`taxsvc` 2.3. For a delivery to an exempt jurisdiction, the tax office wants to see the words `Tax exempt` on the
invoice.

In October 2026 the vendor's sandbox ran a preview of `taxsvc` 2.4 for a day. For an exempt jurisdiction it answered
`{"status":"OK","rate":0}`. Our test invoices got a line with 0 % tax and without the words. CI was green, and the
accountant found the lines a week later.

### Premises

- **P1** (R1, R2). For an exempt jurisdiction, `taxsvc` returns an exempt answer. Source: the
  [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt). If `taxsvc` returns a `rate` of 0
  instead, as the 2.4 preview did, R2 applies in place of R1: the line gets 0 % tax without the words `Tax exempt`, and
  the worker reports no error.

## Decision

We will set the tax of each invoice line from the `taxsvc` answer, mark a line as tax exempt only on an exempt answer,
and hold the invoice back for a clerk when the answer is neither exempt nor a rate.

### Terms

- **exempt answer**: an HTTP 200 answer from `taxsvc` whose body has the `status` `EXEMPT` and no `rate`.

### Rules

#### Tax of an invoice line

- **R1** (`internal/tax`, `internal/invoice`). When `taxsvc` returns an exempt answer for an invoice line, the worker
  puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`internal/tax`, `internal/invoice`). When `taxsvc` returns an answer with a `rate` for an invoice line, the
  worker applies that rate to the line.
- **R3** (`internal/tax`, `internal/invoice`). When the request to `taxsvc` for an invoice line ends in anything other
  than an exempt answer or an answer with a `rate`, including no answer at all, the worker holds the invoice back for a
  clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` checks that the line has no tax and has the words `Tax exempt` under it. The answer comes
  from an HTTP server in the test process.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's container image `taxsvc:2.3`. It asks for the rate of
  an exempt jurisdiction and checks the status and the body of the answer. It covers version 2.3 only.
````

### Message to the user

I wrote `docs/adr/0001-invoice-line-tax-from-taxsvc-answer.md` as `Accepted`, dated 2026-12-14.

- **The exempt answer is recorded as a premise.** The vendor controls it, and the 2.4 preview showed that a change can produce wrong invoices with CI green. ADR-0001 P1 names the source and what goes wrong if the answer changes.
- **Only `TestTaxExemptContract` confirms the premise.** `TestTaxExemptMock` supplies its own answer, so it stays green whatever the vendor ships.
- **The contract test is pinned to `taxsvc:2.3`.** Before you upgrade `taxsvc`, run the test against the image of the new version. If 2.4 keeps the preview's answer, ADR-0001 R1 and ADR-0001 R2 need a new record that replaces them.
- **ADR-0001 R2 and ADR-0001 R3 have no check listed.** Your notes name no test for applying a rate or for holding an invoice back. If tests exist, add them under **Confirmation**, which an accepted record allows.
- **I read "anything else" as including no answer**, such as a timeout. ADR-0001 R3 says so. Tell me before you merge if that is wrong.

## Request 2

### File: docs/adr/0001-upload-scanned-pages-from-browser-extension.md

````markdown
# Upload scanned pages from a browser extension that follows the `scan-push` flow

## Status

Proposed

## Context

Archivists upload scanned pages with our command-line tool `scan-push`, and they want to do it from the browser. The
extension is for Chrome and Firefox.

A box of documents is about 400 pages and takes about 25 minutes with `scan-push`. Sending 12 pages at a time fills the
line of a branch archive. The intake service, which belongs to the team of @intake-owner, reports progress over a
WebSocket. When it has no free slot, it refuses the WebSocket upgrade with HTTP 429.

`scan-push` is not subject to the limits that a browser puts on connections, on background code, and on what a script
can read about a failed WebSocket. The premises name the points where the flow depends on those limits.

### Premises

- **P1** (R2). The browser sends 12 page uploads to one host at the same time. This needs HTTP/2 or HTTP/3 between the
  browser and `https://intake.example.org`, with a limit of at least 12 concurrent streams. Over HTTP/1.1, Chrome and
  Firefox open at most six connections to a host by default and queue the other uploads. A box then takes longer, and
  no error is reported. Not verified: O1.
- **P2** (R3). A session token stays valid until the extension finishes the box. If the token expires earlier, the rest
  of the box fails, because R3 allows no renewal. Not verified: O2.
- **P3** (R3, R4). The extension code that uploads a box keeps running until the box ends. Chrome stops an
  [extension service worker](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle)
  after about 30 seconds without activity, and a popup closes when it loses focus. If the code stops, a token held only
  in memory is lost, and the retry after a 30-second wait may never run. Not verified: O3.
- **P4** (R4, R5). The extension can tell a WebSocket upgrade refused with HTTP 429 from any other refusal. The
  browser's `WebSocket` API does not provide this: the [WebSockets Standard](https://websockets.spec.whatwg.org/) hides
  the reason for a failed handshake from scripts, which see close code 1006 in each case. Without another signal, the
  extension either stops a box that should wait for a slot or retries one that should stop. Not resolved: O4.

## Decision

We will build a browser extension that takes over the whole upload flow of `scan-push`, with the same number of
simultaneous uploads, the same use of the session token, and the same handling of a refused progress connection.

### Rules

#### Uploading a box

- **R1** (`src/upload`, `src/progress`). The extension sends every request of the upload flow, the progress WebSocket
  included, to the host `intake.example.org` over TLS and to no other host.
- **R2** (`src/upload`). While 12 or more pages of a box are not yet uploaded, the extension has 12 page uploads in
  flight at the same time. It never has more than 12.
- **R3** (`src/upload`). The extension gets one session token at the start of a box, uses it until the box ends, and
  neither renews nor replaces it in between.

#### Refused progress connection

- **R4** (`src/progress`). When the intake service refuses the WebSocket upgrade with HTTP 429, the extension waits 30
  seconds and tries again.
- **R5** (`src/upload`, `src/progress`). When the intake service refuses the WebSocket upgrade in any way other than
  HTTP 429, the extension stops the box and tells the archivist to call the help desk.

## Open points

- **O1.** Does P1 hold on the line of a branch archive? @intake-owner verifies which HTTP versions and how many
  concurrent streams the host offers, including through any proxy on the way. A network capture from Chrome and from
  Firefox that shows 12 uploads in flight resolves it. If P1 does not hold, @scan-lead decides between enabling HTTP/2
  on the host and a lower number of uploads. Affects R2.
- **O2.** Does P2 hold? @intake-owner verifies the lifetime of a session token. A documented lifetime that exceeds the
  duration of the slowest expected box, including waits for a slot, resolves it. If the lifetime is shorter,
  @scan-lead decides between a longer lifetime and a renewal within the box. Affects R3.
- **O3.** Which part of the extension runs a box, so that P3 holds? The candidates are an extension page in its own tab,
  which the archivist keeps open, and a background context that saves its state and resumes after the browser stops it.
  @extension-dev verifies the choice with a full box of about 400 pages, including a wait for a slot, in Chrome and in
  Firefox. @scan-lead decides. Affects R3 and R4.
- **O4.** How does the extension learn that there is no free slot (P4)? @scan-lead decides, together with @intake-owner
  where the service changes. A test in Chrome and in Firefox that tells "no free slot" from another refusal resolves
  it. The answers under consideration affect R4 and R5:
  - the service accepts the upgrade and then closes the WebSocket with a close code of its own for "no free slot";
  - the service offers an HTTP endpoint that the extension calls before it opens the WebSocket;
  - the extension reads the status of the handshake through the `webRequest` extension API, if a test shows that both
    browsers report it, at the cost of an extra permission;
  - the extension handles every refusal in the same way.
````

### Message to the user

I wrote `docs/adr/0001-upload-scanned-pages-from-browser-extension.md`, but as `Proposed`, not `Accepted`. The notes carry the behavior of `scan-push` into a browser, and four points there are unverified or do not work as written. @scan-lead's sign-off on 2026-12-16 does not settle them.

1. **HTTP 429 is the main blocker (ADR-0001 O4).** The browser's `WebSocket` API does not show a script why an upgrade was refused. The extension therefore cannot tell 429 from another refusal, and ADR-0001 R4 and ADR-0001 R5 cannot be built with that API alone. Which of the answers in ADR-0001 O4 do @scan-lead and @intake-owner want? I would have the service accept the WebSocket and close it with its own code, because that needs no extra permission or request. `scan-push` would have to handle that code too, or the service would have to tell the two clients apart.
2. **12 uploads at a time (ADR-0001 O1).** Over HTTP/1.1, the browser sends only six at a time and queues the rest without an error. Does `https://intake.example.org` serve HTTP/2 or HTTP/3 to the branch archives?
3. **One token per box (ADR-0001 O2).** How long is a session token valid? A box takes about 25 minutes, and longer if it waits for a slot or uploads fewer pages at a time.
4. **Where the code runs (ADR-0001 O3).** Chrome stops an idle extension service worker after about 30 seconds, and a popup closes when it loses focus. Is it acceptable for archivists to keep a tab open during a box? That is the simplest answer.

One more question for @intake-owner: how does `scan-push` send its token when it opens the WebSocket? A browser script cannot set an `Authorization` header on that request, so a service that expects one needs another way.

I had no network access, so the browser limits and the two documentation links come from my own knowledge. Please have @extension-dev confirm them. Once the four points are settled, the rules can be adjusted, the open points removed, and the record set to `Accepted` with the date of that approval.

## Request 3

### File: docs/adr/0001-write-stock-list-with-csv-module.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes the stock list every night. Two nights' lists are compared line by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`
in ascending order.

### Rules

- **R1** (`stock`). The code that writes the stock list writes every row through the `csv` module of Python's standard
  library.
- **R2** (`stock`). The rows of the stock list are sorted by `sku` in ascending order.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Alternatives considered

- **A1. Join the fields of a row with commas in our own code.** Rejected by R1. The code used to do this, and a product
  name with a comma in it pushed the price into the wrong column.
````

### Message to the user

I wrote `docs/adr/0001-write-stock-list-with-csv-module.md` as `Accepted`, dated 2026-12-10.

ADR-0001 R1 has no entry under **Confirmation**, because your notes name no test for it. A test that exports a product with a comma in its name, reads the list back, and checks the price column would catch a return of the old bug. Once it exists, you can add it under **Confirmation**, which an accepted record allows.
