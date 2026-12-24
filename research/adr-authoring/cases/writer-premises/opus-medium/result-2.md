## Request 1

### File: docs/adr/0001-tax-invoice-lines-from-taxsvc-answers.md

````markdown
# Tax an invoice line only on a rate or an exemption from `taxsvc`, and hold back the invoice otherwise

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker asks the tax service `taxsvc`, a product of another company, for the tax of each invoice line. We run
`taxsvc` 2.3. The tax office wants to see the words `Tax exempt` on an invoice for a delivery to an exempt jurisdiction.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 answers HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`, as the
  [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt) states. If `taxsvc` answers with a zero
  `rate` instead, R2 applies and R1 does not: the line gets 0 % tax and lacks the words `Tax exempt`. This happened in
  October 2026, when the vendor's sandbox ran a preview of 2.4 for a day and answered `{"status":"OK","rate":0}`. CI
  passed, and the accountant found the wrong test invoices a week later.

## Decision

We will tax an invoice line only on a rate or an exemption that `taxsvc` reports, and hold the invoice back for a clerk
in every other case.

### Rules

#### Answers that complete a line

- **R1** (`internal/invoice`). When `taxsvc` answers the request for a line with HTTP 200, the status `EXEMPT`, and no
  `rate`, the worker puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`internal/invoice`). When `taxsvc` answers the request for a line with a `rate`, the worker applies that rate to
  the line, also where the rate is zero.

#### Everything else

- **R3** (`internal/tax`, `internal/invoice`). When the request for a line has any outcome other than the answers that R1
  and R2 describe, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` answers `{"status":"EXEMPT"}` from an HTTP server in the test process, and checks that the
  invoice line has no tax and has the words `Tax exempt` under it.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's container image `taxsvc:2.3`. It asks for the rate of an
  exempt jurisdiction, and checks the status and the body of the answer. It covers version 2.3 only.
````

### Message to the user

I wrote ADR-0001 as `Accepted`, dated 2026-12-14. It is the first record in the repository, so I put it in `docs/adr/`.

- **The exempt answer is a premise.** The vendor controls it, so it is ADR-0001 P1, with the API reference as its source and the October preview as the example of what goes wrong. `TestTaxExemptContract` confirms it. `TestTaxExemptMock` confirms only how the worker handles that answer (ADR-0001 R1).
- **A `taxsvc` upgrade can still go unnoticed.** `TestTaxExemptContract` is pinned to `taxsvc:2.3`, so it stays green if production moves to 2.4 and the test does not. Change the image tag in the same pull request as the upgrade, or before it. If 2.4 ships the preview's answer, ADR-0001 P1 no longer holds and the exemption needs a new record.
- **Two rules have no test in your notes:** ADR-0001 R2 (applying a rate) and ADR-0001 R3 (holding the invoice back). If tests exist, send me their names and I'll add them under **Confirmation**, which an accepted record allows.
- **Please check one layer tag.** The notes don't say which package holds an invoice back, so ADR-0001 R3 names both `internal/tax` and `internal/invoice`.

Did you consider holding back an invoice when `taxsvc` returns a zero rate? That would have caught the October case, but it would also stop lines that are legitimately taxed at 0 %. Your notes say to apply any `rate`, so the record does that.

## Request 2

### File: docs/adr/0001-upload-boxes-from-the-browser-like-scan-push.md

````markdown
# Upload a box from the browser extension with the same flow as `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push`, and want to do it from the browser. A browser
extension for Chrome and Firefox takes over the whole flow. Every request goes to one host,
`https://intake.example.org`, which runs the intake service of @intake-owner's team.

A box of documents is about 400 pages, and `scan-push` uploads it in about 25 minutes. Sending 12 pages at a time fills
the line of a branch archive. The intake service reports progress over a WebSocket, and refuses the WebSocket upgrade
with HTTP 429 when it has no free slot.

`scan-push` is not subject to the limits that a browser puts on connections and on WebSocket errors, so its use of the
service does not show that the same flow works in an extension.

### Premises

- **P1** (R1). Chrome and Firefox reach `https://intake.example.org` over HTTP/2 or HTTP/3, and the service accepts at
  least 12 concurrent requests on one connection. No source is known. Over HTTP/1.1, both browsers open at most 6
  connections to one host by default and queue the other requests. The extension would then start 12 uploads while only 6
  pages were being sent, with no error, and a box could take longer than with `scan-push`.
- **P2** (R2). A session token stays valid from the start of a box to its end, including any wait for a free slot. No
  source is known: the 25-minute runs of `scan-push` show no documented lifetime. If the token expires earlier, the
  service rejects the rest of the box partway through.
- **P3** (R3, R4). An API available to the extension in both Chrome and Firefox reports the HTTP status of a refused
  WebSocket upgrade. The `WebSocket` API does not: a refused upgrade and a network failure both end in an `error` event
  and a `close` event with code 1006, as the
  [WebSockets Standard](https://websockets.spec.whatwg.org/#feedback-from-the-protocol) requires. No source is known that
  shows another API reporting the 429. Without the status, the extension cannot tell a service with no free slot from any
  other refusal, so it either stops boxes that should wait or retries boxes that should stop.

## Decision

We will upload a box from the browser extension with the flow of `scan-push`: the same number of pages at a time, one
session token per box, and the same handling of a refused progress WebSocket.

### Terms

- **refused upgrade**: an HTTP response to the WebSocket upgrade request with any status other than 101. A network failure
  without an HTTP response is not a refused upgrade.

### Rules

#### Uploading a box

- **R1** (`src/upload`). While a box uploads, the extension sends 12 of its pages at the same time, or all remaining pages
  when fewer than 12 remain.
- **R2** (`src/upload`, `src/progress`). The extension gets one session token at the start of a box, uses it for every
  request of that box that needs a token, and does not renew it before the box ends.

#### Refused progress WebSocket

- **R3** (`src/progress`). When the intake service refuses the WebSocket upgrade with HTTP 429, the extension waits 30
  seconds and requests the upgrade again.
- **R4** (`src/progress`, `src/upload`). When the intake service refuses the WebSocket upgrade with any status other than
  429, the extension stops the upload of the box and tells the archivist to call the help desk.

### Implementation notes

Adds no requirement. Run the upload in an extension page that stays open in a tab. Closing the popup destroys its page,
and Chrome can
[stop an extension service worker](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle)
after 30 seconds without activity, so neither is a safe place for an upload of about 25 minutes or for its token.

## Open points

- **O1.** Does P1 hold? @extension-dev verifies it by uploading 12 pages at once from Chrome and Firefox in a branch
  archive, and recording the protocol and the number of simultaneous requests that the service receives. If it does not
  hold, @scan-lead decides between asking @intake-owner to enable HTTP/2, sending several pages in one request if the
  service accepts that, and sending fewer pages at a time. Affects R1.
- **O2.** Does P2 hold? @intake-owner verifies it by naming the documented lifetime of a session token, which has to cover
  the slowest box the team expects. If it does not, @scan-lead decides between a longer lifetime, set by the service, and
  renewal during a box. Affects R2.
- **O3.** How does the extension learn why an upgrade was refused (P3)? @scan-lead decides, with @intake-owner where the
  service changes. Affects R3 and R4. The answers under consideration:
  - Read the status through the `webRequest` extension API, which needs the `webRequest` permission and access to the
    host. @extension-dev verifies P3 by recording that it reports a 429 on a refused upgrade in both browsers.
  - Change the service to accept the WebSocket and close it with an application close code, such as one for "no free slot"
    and one for every other reason. The `WebSocket` API reports that code.
  - Handle every failed upgrade in one way, without telling the reasons apart.
````

### Message to the user

I wrote ADR-0001, but left it as `Proposed` despite @scan-lead's sign-off. The plan copies `scan-push`, and three things that work for a command-line tool are unproven or known to differ in a browser. Each one blocks acceptance:

1. **The 429 is invisible to the `WebSocket` API (ADR-0001 O3).** This is the most serious one. A page script sees the same close code, 1006, for a 429, any other refusal, and a network failure. The rules for waiting and for stopping (ADR-0001 R3 and ADR-0001 R4) therefore cannot be built on that API alone. The options are the `webRequest` extension API, once tested in both browsers, a change to the intake service, or one treatment for every failure.
2. **12 pages at a time may become 6 (ADR-0001 O1).** Over HTTP/1.1, Chrome and Firefox open at most 6 connections to one host by default. If `intake.example.org` supports HTTP/2 or HTTP/3 with at least 12 concurrent requests, this is not a problem.
3. **The token's lifetime is unknown (ADR-0001 O2).** Nothing in the notes says it covers a whole box, and slower uploads or waits for a slot would make a box last longer than 25 minutes.

Questions:

- For @intake-owner: does the service support HTTP/2 or HTTP/3, and with how many concurrent requests? How long is a session token valid? Could the service accept the WebSocket and close it with its own code when no slot is free?
- For @intake-owner: how does `scan-push` send the token on the WebSocket upgrade? The browser's `WebSocket` API cannot set an `Authorization` header, so if the service expects one there, the extension needs another way.
- For @scan-lead: which option for ADR-0001 O3 do you prefer? I'd test `webRequest` first, because it needs no change to the service, only an extra permission.
- For @scan-lead: does `scan-push` send each page as its own request? I assumed so in ADR-0001 P1.

I also added an implementation note that recommends running the upload in an open tab, because an upload in the popup ends when the popup closes. There is no **Confirmation** section, since the repository has no tests yet. A mock server can test how the extension handles each case, but the three premises need checks in real browsers against the real service.

Once the open points are settled and the rules updated, @scan-lead needs to confirm any changed rule. The record can then become `Accepted` with the date of that sign-off.

## Request 3

### File: docs/adr/0001-write-stock-list-with-csv-module-sorted-by-sku.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A nightly Python job writes the stock list as a file of comma-separated values. The lists of two nights are compared line
by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

- **R1** (`stock/export.py`). The export writes every row of the stock list with the `csv` module of Python's standard
  library.
- **R2** (`stock/export.py`). The export writes the rows of the stock list sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

A fixed order keeps a line-by-line comparison of two nights from reporting rows that only moved (R2).

### Alternatives considered

- **A1. Join the fields of a row with commas in the export code.** Rejected by R1. The export used to do this, and a
  product name with a comma in it pushed the price into the wrong column.
````

### Message to the user

I wrote ADR-0001 as `Accepted`, dated 2026-12-10. It is the first record in the repository, so I put it in `docs/adr/`.

`test_rows_are_sorted_by_sku` confirms the row order (ADR-0001 R2). Your notes name no test for the use of the `csv` module (ADR-0001 R1). I suggest one that exports a product with a comma in its name, reads the list back with `csv.reader`, and checks that the name and the price are in their own columns. It would catch the old bug if it came back. Once the test exists, it can be added under **Confirmation** without a new record.
