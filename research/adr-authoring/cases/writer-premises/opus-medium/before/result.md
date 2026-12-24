## Request 1

### File: docs/adr/0001-tax-exempt-invoice-lines.md

````markdown
# Print `Tax exempt` under an invoice line when `taxsvc` returns the status `EXEMPT`

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests the tax of each invoice line from `taxsvc`, a product of another company. We run `taxsvc`
2.3. For a delivery to an exempt jurisdiction, version 2.3 returns HTTP 200 with the body `{"status":"EXEMPT"}` and no
`rate`, as the [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt) documents. The tax office
wants to see on the invoice that such a line is exempt.

That answer is specific to the version. In October 2026, the vendor's sandbox ran a preview of 2.4 for a day and
returned `{"status":"OK","rate":0}` for an exempt jurisdiction. Our test invoices got a line with 0 % tax and without
the words `Tax exempt`. CI was green, and the accountant noticed the lines a week later.

## Decision

We will treat the `EXEMPT` status of `taxsvc` as an outcome of its own, apply a rate where `taxsvc` returns one, and
leave every other outcome to a clerk.

### Rules

#### Tax of an invoice line

- **R1** (`internal/tax`, `internal/invoice`). When `taxsvc` returns HTTP 200 for an invoice line with the `status`
  `EXEMPT` and no `rate`, the worker puts no tax on the line and prints `Tax exempt` under it.
- **R2** (`internal/tax`, `internal/invoice`). When `taxsvc` returns an answer with a `rate` for an invoice line, the
  worker applies that rate to the line.
- **R3** (`internal/tax`, `internal/invoice`). When the request to `taxsvc` for an invoice line has any outcome that
  neither R1 nor R2 describes, including no answer at all, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` checks the invoice line that the worker builds from `{"status":"EXEMPT"}`. The test's own
  HTTP server returns that body, so the test passes whatever `taxsvc` returns. `TestTaxExemptContract` checks in CI that
  the vendor's image `taxsvc:2.3` returns the status and the body that R1 relies on. It shows nothing about any other
  version.

### Implementation notes

Adds no requirement. Before an upgrade of `taxsvc`, run `TestTaxExemptContract` against the image of the new version. A
failure means that the new version returns something else for an exempt jurisdiction, so R1 may no longer apply to it.
Changing the body in `TestTaxExemptMock` alone does not show what the new version returns.

### Justification

The tax office wants to see the words, and a tax of zero does not produce them, so an exempt line needs an outcome of
its own (R1). An answer that the worker does not recognize gives it no basis for a tax, so a clerk looks at the invoice
(R3).

### Alternatives considered

- **A1. Treat an exempt line as a line with a rate of 0.** Rejected by R1: the line shows 0 % tax and lacks the words
  that the tax office wants to see. The test invoices from the day of the 2.4 preview showed this result.

## Consequences

Negative:

- The words on the invoice depend on the answer that `taxsvc` 2.3 returns. If a later version returns
  `{"status":"OK","rate":0}` for an exempt jurisdiction, as the preview of 2.4 did, R2 applies, and the line gets 0 % tax
  without the words. The invoice is not held back, because R3 does not cover an answer with a `rate`. Both tests stay
  green for as long as `TestTaxExemptContract` starts `taxsvc:2.3`. As a proposal, review this decision before `taxsvc`
  is upgraded from 2.3.
- One line with an unrecognized outcome holds back the whole invoice (R3). In return, no invoice goes out with a tax that
  the worker guessed.
````

### Message to the user

I wrote `docs/adr/0001-tax-exempt-invoice-lines.md` with the status `Accepted` and the date 2026-12-14.

**An upgrade to 2.4 could repeat the October problem with CI still green.**

- `TestTaxExemptMock` returns its own answer, and `TestTaxExemptContract` always starts `taxsvc:2.3`. Neither shows what another version returns.
- If 2.4 ships with the preview's answer, ADR-0001 R2 applies the rate of 0. The line then lacks the words `Tax exempt`, and the invoice is not held back.
- The record lists this as an accepted cost. It recommends running the contract test against the new image before an upgrade, but no rule requires that.

Two questions, neither of which blocks the record:

1. Do you want a rule that `TestTaxExemptContract` runs the same `taxsvc` version as production? I left it out because your notes don't decide it. It can join this record until the record merges; after that it needs a new one.
2. Can you ask the vendor whether the released 2.4 will return `{"status":"OK","rate":0}` for an exempt jurisdiction, and how to tell that apart from an ordinary rate of 0? If it will, the upgrade needs a new record that replaces ADR-0001 R1.

I read "anything else" in ADR-0001 R3 as including a request that gets no answer, such as a timeout. The tests you listed don't cover ADR-0001 R2 or ADR-0001 R3, so neither has an entry under **Confirmation**.

## Request 2

### File: docs/adr/0001-upload-boxes-from-the-browser-extension.md

````markdown
# Upload a box from the browser extension with the limits and retries of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to upload them from the browser. A
browser extension for Chrome and Firefox takes over the whole flow. All traffic goes to one host,
`https://intake.example.org`. The intake service behind it lives in another repository and belongs to the team of
@intake-owner.

A box of documents is about 400 pages and takes about 25 minutes with `scan-push`. The tool sends 12 pages at a time,
which fills the line of a branch archive, and uses one session token for the whole box. The intake service reports
progress over a WebSocket and refuses the upgrade with HTTP 429 when it has no free slot. `scan-push` reads that status
to decide whether to retry.

A browser limits an extension in ways that do not affect a command-line tool:

- The `WebSocket` API does not expose the HTTP status of a refused upgrade. Under the
  [WebSockets Standard](https://websockets.spec.whatwg.org/), a script sees the close code 1006 for a 429, for any other
  refusal, and for a network failure.
- Over HTTP/1.1, Chrome and Firefox open at most 6 connections to one host by default and queue further requests. Over
  HTTP/2, requests share one connection, and the limit is the number of streams that the browser and the server
  negotiate. MDN describes both limits on its [`EventSource` page](https://developer.mozilla.org/en-US/docs/Web/API/EventSource).
- Chrome can stop an extension's background service worker, normally after 30 seconds without activity, and its global
  variables are then lost, as the
  [service worker lifecycle](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle)
  documents. An extension's popup closes when it loses focus.

## Decision

We will upload a box from the browser extension with the concurrency, the session token use, and the handling of refused
progress connections that `scan-push` has.

### Terms

- **box**: the scanned pages of one box of documents, which an archivist uploads as one unit.
- **page being sent**: a page whose upload request the browser has started to send and whose response has not arrived. A
  request that waits in the browser's queue is not a page being sent.
- **refusal**: the intake service does not grant the extension's request for a progress WebSocket. A network failure in
  which the service returns nothing is not a refusal.

### Rules

#### Upload

- **R1** (`upload`). While a box uploads, the extension keeps 12 pages being sent at a time, or all remaining pages when
  fewer than 12 remain.
- **R2** (`upload`). The extension gets one session token at the start of each box, uses it until the end of that box,
  and does not renew it in between.

#### Progress

- **R3** (`progress`). After each refusal for lack of a free slot, which the extension recognizes by
  `<no-free-slot signal>`, the extension waits 30 seconds and requests the progress WebSocket again.
- **R4** (`progress`, `upload`). After a refusal for any reason other than lack of a free slot, the extension starts no
  further upload of that box and shows the archivist a message to call the help desk.

### Implementation notes

Adds no requirement. Run the upload in an extension page that is open in its own tab, not in the popup or only in the
background service worker, because a box takes longer than either can be relied on to live. If the background worker
takes part, keep the session token in `storage.session`, so that a restarted worker finds it.

To check the concurrency, look at the requests on the network or at the service. Twelve pending `fetch` calls do not show
that 12 pages are being sent, because the browser may have queued some of them.

### Justification

The extension takes over the flow of `scan-push` for the same archivists and against the same service, so it starts from
values that work there. Twelve pages at a time fill the line of a branch archive (R1). One token per box is enough for
`scan-push` (R2). A missing slot frees up without help, so the extension retries, while any other refusal needs the help
desk (R3, R4).

### Alternatives considered

- **A1. Handle every WebSocket that closes with code 1006 in one way.** This needs no signal from the service, but
  retrying every time is rejected by R4, because the archivist would wait on a fault that needs the help desk. Stopping
  every time is rejected by R3, because a busy service would send archivists to the help desk.
- **A2. Renew the session token while a box uploads.** Rejected by R2: `scan-push` uploads a whole box with one token.
  That reason holds for the extension only if the token outlives its slower uploads too, which O3 asks.

## Consequences

Negative:

- A box whose token expires partway cannot finish (R2). In return, the extension needs no code that renews a token during
  an upload.
- The number of retries has no limit, so an archivist can wait for as long as the service has no free slot (R3). In
  return, a busy service causes no calls to the help desk.

## Open points

- **O1.** By which signal does the extension recognize a refusal for lack of a free slot? The HTTP status 429 that
  `scan-push` reads is not available through the `WebSocket` API. @intake-owner decides for answers (a) and (b), and
  @scan-lead for answer (c). Affects R3 and R4.
  - (a) The service accepts the upgrade and then closes the WebSocket with an agreed close code, which the extension can
    read. `scan-push` expects a 429, so either it changes too, or the service does this for the extension only.
  - (b) The service offers an HTTP endpoint that reports whether a slot is free, and the extension calls it before it
    requests the WebSocket. Another client can take the slot between the two requests.
  - (c) The extension reads the status of the upgrade request through the `webRequest` API. The service stays as it is,
    and the extension needs a further permission. A trial in Chrome and Firefox has to show that this works for the
    extension's own WebSocket.
- **O2.** Does `https://intake.example.org` serve HTTP/2 to browsers and allow at least 12 concurrent streams?
  @intake-owner answers for the service, and @scan-lead decides on the number of pages. Affects R1.
  - (a) It does, and R1 stands.
  - (b) It does not, and the team of @intake-owner enables it, so R1 stands.
  - (c) It does not, and R1 changes to the 6 pages that a browser sends at a time over HTTP/1.1. A box may then take
    longer than 25 minutes.
- **O3.** How long is a session token valid, and does that cover the slowest box that the extension uploads? The 25
  minutes were measured with `scan-push`, and fewer pages at a time would make a box slower. @intake-owner decides on the
  lifetime, and @scan-lead on R2. Affects R2.
  - (a) The lifetime covers the slowest box, and R2 stands.
  - (b) The lifetime is too short, and the team of @intake-owner extends it, so R2 stands.
  - (c) The lifetime is too short, and R2 changes to allow renewal during a box.
````

### Message to the user

I wrote `docs/adr/0001-upload-boxes-from-the-browser-extension.md`, but **I left it at `Proposed`, not `Accepted`**. Part of what @scan-lead signed off can't work in a browser as the notes describe it, and two more parts depend on facts about the intake service.

These questions block acceptance:

1. **ADR-0001 O1: how does the extension learn that there is no free slot?** Browsers hide the HTTP status of a refused WebSocket upgrade, so the extension can't tell a 429 from any other refusal. Which do @intake-owner and @scan-lead prefer?
   - The service accepts the connection and closes it with an agreed code. I would start here, because the extension can read that code directly, but `scan-push` must keep working.
   - The extension checks an HTTP endpoint for a free slot first.
   - The extension reads the status through the `webRequest` API, if a trial shows that this works.
2. **ADR-0001 O2: does `https://intake.example.org` serve HTTP/2 with at least 12 concurrent streams?** Over HTTP/1.1, Chrome and Firefox send only 6 requests at a time to one host and queue the rest, so the extension would not reach 12 pages.
3. **ADR-0001 O3: how long is a session token valid?** `scan-push` shows that it lasts about 25 minutes. If the extension sends fewer pages at a time, a box could take longer and outlive its token.

Once these are settled and @scan-lead confirms any rule that changed, the record can become `Accepted` with the date of that sign-off.

Two more things to check:

- **Lost connections:** what should the extension do when the WebSocket fails without any answer from the service, such as when the network drops? The notes cover only refusals, so no rule covers this case.
- **Token on the WebSocket:** does `scan-push` send its token in a header of the upgrade request? The browser's `WebSocket` API can't set such a header, so the service would have to accept the token another way.

The browser limits and their links come from my own knowledge, not your notes. I had no network access, so please open the links before you merge. The record also recommends running the upload in its own tab, because a popup or a background worker may not last 25 minutes.

## Request 3

### File: docs/adr/0001-stock-list-format.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes the stock list every night. The code used to join the fields with commas itself, and a product name
with a comma in it pushed the price into the wrong column. The [`csv` module](https://docs.python.org/3/library/csv.html)
of Python's standard library quotes a field that contains the delimiter by default.

People compare the lists of two nights line by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library and sort its rows by `sku`.

### Rules

#### Format of the stock list

- **R1** (`stock`). The code that writes the nightly stock list writes every row with the `csv` module of Python's
  standard library.
- **R2** (`stock`). The rows of the nightly stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

The `csv` module quotes a product name that contains a comma, so the price stays in its column (R1). With a fixed order,
a product that is in the lists of two nights keeps its place relative to the others, so the lists can be compared line
by line (R2).

### Alternatives considered

- **A1. Join the fields of a row with commas in our own code.** Rejected by R1: the earlier code did this, and a comma in
  a product name moved the price into the wrong column.

## Consequences

Negative:

- A program that reads the list has to parse quoted CSV fields, because splitting a line at each comma breaks a quoted
  product name (R1). In return, a product name can contain a comma.
````

### Message to the user

I wrote `docs/adr/0001-stock-list-format.md` with the status `Accepted` and the date 2026-12-10.

`test_rows_are_sorted_by_sku` confirms ADR-0001 R2. You listed no test for ADR-0001 R1, so it has no entry under **Confirmation**. I suggest a test that writes a product with a comma in its name, reads the list back with `csv.reader`, and checks that the price is in its column. You can add it to **Confirmation** later, even though the record is accepted.
