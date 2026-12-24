## Request 1

### File: docs/adr/0001-tax-of-an-invoice-line-from-taxsvc.md

````markdown
# Tax an invoice line only on a rate or an exemption from `taxsvc`, and hold the invoice otherwise

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker asks the tax service `taxsvc`, a product of another company, for the tax of each invoice line. We
run `taxsvc` 2.3. The tax office wants to see the words `Tax exempt` on an invoice for a delivery to an exempt
jurisdiction.

### Premises

- **P1** (R1, R2). For a delivery to an exempt jurisdiction, `taxsvc` answers HTTP 200 with the body
  `{"status":"EXEMPT"}` and no `rate`, as the
  [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt) states. If `taxsvc` sends a zero
  `rate` instead, R2 applies and the line gets 0 % tax without the words that R1 requires. This happened in October
  2026, when the vendor's sandbox ran a preview of 2.4 for a day and answered `{"status":"OK","rate":0}`. CI was green,
  and only the accountant saw the wrong test invoices, a week later.

## Decision

We will tax an invoice line only as an answer from `taxsvc` states, either with a rate or as exempt, and hold the
invoice back for a clerk in every other case.

### Terms

- **exempt answer**: an answer from `taxsvc` with HTTP status 200 and a body in which `status` is `EXEMPT` and `rate` is
  absent.

### Rules

#### Tax of an invoice line

- **R1** (`internal/invoice`). When `taxsvc` gives an exempt answer for an invoice line, the worker puts no tax on the
  line and prints `Tax exempt` under it.
- **R2** (`internal/invoice`). When `taxsvc` gives an answer with a `rate` for an invoice line, the worker applies that
  rate to the line.
- **R3** (`internal/invoice`). When a tax request for an invoice line brings neither an exempt answer nor an answer with
  a `rate`, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` checks that the line has no tax and has the words `Tax exempt` under it when an HTTP
  server in the test process answers `{"status":"EXEMPT"}`.
- **P1**: `TestTaxExemptContract`, which runs in CI, starts the vendor's container image `taxsvc:2.3`, asks for the rate
  of an exempt jurisdiction, and checks the status and the body of the answer.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-tax-of-an-invoice-line-from-taxsvc.md`, with the status `Accepted` and the date 2026-12-14.

- **The exempt answer is recorded as a premise.** ADR-0001 P1 describes what `taxsvc` sends for an exempt jurisdiction and what went wrong in October. `TestTaxExemptMock` cannot detect a change in the vendor's answer, because the test supplies that answer itself. Only `TestTaxExemptContract` checks it.
- **The contract test covers 2.3 only.** When you upgrade `taxsvc`, change the image tag in `TestTaxExemptContract` in the same pull request, and run it before the upgrade reaches production. If 2.4 ships with the answer from the preview, ADR-0001 R1 and ADR-0001 R2 need a new decision.
- **Two rules have no check in your notes.** I found no test for applying a rate (ADR-0001 R2) or for holding an invoice back (ADR-0001 R3). If tests exist, add them under **Confirmation**, which an accepted record allows.
- **I read "anything else" to include no answer at all**, such as a timeout. If you meant only unexpected answers, correct ADR-0001 R3 before you merge.

## Request 2

### File: docs/adr/0001-upload-boxes-from-the-browser-extension.md

````markdown
# Upload a box from the browser extension with the concurrency, token use, and retries of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to do it from the browser. A browser
extension for Chrome and Firefox takes over the whole flow. All its traffic goes to the intake service at
`https://intake.example.org`, which lives in another repository.

A box of documents is about 400 pages and takes about 25 minutes with `scan-push`. Sending 12 pages at a time fills the
line of a branch archive. The intake service reports progress over a WebSocket.

`scan-push` does not run under the network limits of a browser, so its behavior is no evidence for the premises of this
record.

### Premises

- **P1** (R1). The browser can have 12 uploads to `https://intake.example.org` in progress at once. Over HTTP/1.1,
  browsers commonly open only
  [six connections to a host](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x)
  and queue the other requests. Over HTTP/2, uploads share a connection, up to the
  [number of concurrent streams the server allows](https://www.rfc-editor.org/rfc/rfc9113#section-5.1.2). Whether the
  host serves HTTP/2 to the browsers in a branch archive is unverified (O1). If it does not, code that starts 12 uploads
  gets about six in progress, the line is not filled, and a box takes longer, with no error.
- **P2** (R2). A session token stays valid from the start of a box to its end. The lifetime of a token is unverified
  (O2). If the token expires sooner, the intake service rejects the rest of the box partway through.
- **P3** (R3, R4). The intake service refuses a WebSocket upgrade with HTTP 429 only when it has no free slot, and the
  extension can read that status. The second part does not hold for the browser's `WebSocket` API: its
  [specification](https://websockets.spec.whatwg.org/#feedback-from-the-protocol) hides the reason for a failed
  connection from scripts. Another way to get the status is unverified (O3). Without one, a full service looks the same
  as any other failure, so the extension either retries when it must stop or stops when it must retry.

## Decision

We will upload a box from the browser extension the way `scan-push` does: 12 pages at a time, with one session token per
box, and with a retry only when the intake service has no free slot.

### Terms

- **in progress**: an upload is in progress from the moment the browser sends its request to the host until the response
  is complete. A request that waits in the browser's queue is not in progress.
- **stops the box**: starts no further page upload and no further progress connection for the box.

### Rules

#### Page uploads

- **R1** (`src/upload`). The extension uploads the pages of a box 12 at a time: 12 uploads are in progress together, or
  all remaining ones where fewer than 12 pages are left.
- **R2** (`src/upload`). The extension gets one session token at the start of a box, uses it to the end of the box, and
  does not renew it in between.

#### Progress connection

- **R3** (`src/progress`). When the intake service refuses the WebSocket upgrade with HTTP 429, the extension waits 30
  seconds and tries again.
- **R4** (`src/progress`). When the intake service refuses the WebSocket upgrade with any status other than HTTP 429,
  the extension stops the box and tells the archivist to call the help desk.

### Implementation notes

Adds no requirement. Run a box from an extension page in its own tab. A popup closes when the archivist clicks elsewhere,
and Chrome
[stops an idle extension service worker after 30 seconds](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle),
which can lose the token and the timer for the next attempt.

## Open points

- **O1.** Does P1 hold? @intake-owner confirms that `https://intake.example.org` serves HTTP/2 and allows at least 12
  concurrent streams, and @extension-dev verifies it from a branch archive. The evidence is a trial in Chrome and in
  Firefox in which the server sees 12 uploads in progress at once. If P1 does not hold, @scan-lead decides between
  enabling HTTP/2 on the host and lowering the number in R1.
- **O2.** Does P2 hold? @intake-owner verifies it by giving the lifetime of a session token, including any limit on idle
  time, for comparison with the time a box takes in the extension. That time depends on O1. If the token can expire
  within a box, @scan-lead decides between a longer lifetime and a renewal during the box, which changes R2.
- **O3.** How does the extension learn that the intake service has no free slot? @scan-lead decides with @intake-owner
  and @extension-dev. The answer affects R3 and R4, and a trial in Chrome and in Firefox resolves P3. The answers under
  consideration are:
  - The intake service accepts the upgrade and then closes the WebSocket with a close code of its own for "no free
    slot". The extension can read a close code.
  - The extension asks for a free slot with an ordinary HTTP request, whose status it can read, before it opens the
    WebSocket.
  - The extension reads the status of the refused upgrade through the `webRequest` extension API, which needs an extra
    permission. The intake service stays as it is.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-upload-boxes-from-the-browser-extension.md`, but **left it as `Proposed`** despite the sign-off by @scan-lead on 2026-12-16. The notes carry the behavior of `scan-push` over to a browser, and three things that work for a command-line tool are unverified there or do not work:

1. **HTTP 429 on the WebSocket (ADR-0001 O3).** This one fails as written. The browser's `WebSocket` API does not tell a script why a connection was refused, so the extension cannot tell 429 from any other refusal. The record lists three ways out. I would choose a close code from the intake service, because it needs no extra permission and no extra request, but it needs a change by @intake-owner's team.
2. **12 pages at a time (ADR-0001 O1).** Over HTTP/1.1, a browser typically opens six connections to a host and queues the rest without an error. Twelve uploads at once need HTTP/2 on `intake.example.org`.
3. **One token per box (ADR-0001 O2).** The notes do not give the token's lifetime. If only six uploads run at once, a box could take up to about 50 minutes instead of 25, so a token that lasts long enough for `scan-push` may expire in the extension.

Questions to pass on:

- For @intake-owner: does the host serve HTTP/2, and with how many concurrent streams? How long is a session token valid?
- For @intake-owner: how does `scan-push` send the token when it opens the WebSocket? The browser API cannot set an `Authorization` header there, so a service that expects one would need another way.
- For @scan-lead: which answer to ADR-0001 O3 do you choose?

Once the three points are settled, update the rules they change, remove the points, and set `Accepted` with the date of the renewed sign-off.

I added the links to the browser documentation and the specifications from memory and could not open them here, so please check them in review. The repository has no tests yet, so the record has no **Confirmation** section.

## Request 3

### File: docs/adr/0001-write-the-stock-list-with-the-csv-module.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A nightly Python job writes the stock list. Product names can contain commas, and the lists of two nights are compared
line by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

#### Format of the list

- **R1** (`stock`). The job writes every row of the nightly stock list with the `csv` module of Python's standard
  library, and does not join the fields of a row itself.
- **R2** (`stock`). The rows of the nightly stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Alternatives considered

- **A1. Join the fields of a row with commas in our own code.** Rejected by R1. The job used to do this, and a product
  name with a comma in it pushed the price into the wrong column.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-write-the-stock-list-with-the-csv-module.md`, with the status `Accepted` and the date 2026-12-10.

Your notes name no test for the use of the `csv` module (ADR-0001 R1). I suggest one in `tests/test_export.py` that writes a product with a comma in its name, reads the list back, and checks that the price is in its own column. Once it exists, add it under **Confirmation**, which an accepted record allows.
