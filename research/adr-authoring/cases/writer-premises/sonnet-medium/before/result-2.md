## Request 1

### File: docs/adr/0001-line-tax-from-taxsvc-response.md

````markdown
# Take each line's tax from the `taxsvc` response, and hold the invoice when the response gives none

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker gets the tax of each invoice line from the tax service `taxsvc`, a product of another company. We run
`taxsvc` 2.3.

For a delivery to an exempt jurisdiction, `taxsvc` 2.3 responds with HTTP 200 and the body `{"status":"EXEMPT"}`, with
no `rate` ([API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt)). The tax office wants to see the words
`Tax exempt` on an exempt line.

In October 2026, the vendor's sandbox ran a preview of 2.4 for a day. It responded with `{"status":"OK","rate":0}` for an
exempt jurisdiction. Our test invoices got a line with 0 % tax and without the words. CI was green, and the accountant
found the problem a week later.

## Decision

We will take the tax of each invoice line from the `taxsvc` response, and hold the invoice back for a clerk when the
response gives neither a rate nor an exemption.

### Terms

- **exempt response**: an HTTP 200 response from `taxsvc` whose body has the `status` `EXEMPT` and no `rate`.
- **rated response**: a response from `taxsvc` that has a `rate`.

### Rules

#### Tax of an invoice line

- **R1** (`invoice`). When `taxsvc` returns an exempt response for a line, the invoice worker puts no tax on the line and
  prints `Tax exempt` under it.
- **R2** (`invoice`). When `taxsvc` returns a rated response for a line, the invoice worker applies that `rate` to the
  line.
- **R3** (`invoice`). When the request to `taxsvc` for a line ends with neither an exempt response nor a rated response,
  the invoice worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process, and checks that the
  line has no tax and has `Tax exempt` under it. The response it serves is our own copy of the vendor's.
  `TestTaxExemptContract`, which runs in CI, checks that the vendor's image `taxsvc:2.3` returns that status and body for
  an exempt jurisdiction. It does not run the invoice worker.

### Implementation notes

Adds no requirement. The calls to `taxsvc` are in `internal/tax`, and the invoice lines are built in `internal/invoice`.

### Justification

The API reference for 2.3 documents the exempt response, so the worker can recognize an exemption from it and print the
words the tax office wants (R1). A response that the worker cannot use for a line goes to a clerk, so the worker does not
guess a tax (R3).

### Alternatives considered

- **A1. Put no tax on a line when the response has no `rate`, whatever else it contains.** An error body or an unknown
  status would then produce an untaxed line that no clerk sees. Rejected by R3.

## Consequences

Negative:

- Each invoice with a line that gets neither response waits for a clerk (R3).
- A `rate` of 0 is applied like any other rate, without the words `Tax exempt` (R2). If a later `taxsvc` version reports
  an exemption as the 2.4 preview did, the October failure happens again, and R3 does not catch it.
- `TestTaxExemptContract` checks the 2.3 image. It says nothing about another version that we might run. Proposed review
  condition: revisit this record before we move to another `taxsvc` version.
````

### Message to the user

I wrote the record as `Accepted`, dated 2026-12-14.

**An upgrade to `taxsvc` 2.4 could repeat the October failure.** If the release behaves like the preview, `ADR-0001 R2` applies the 0 rate and the words are missing. `TestTaxExemptMock` would stay green, and so would `TestTaxExemptContract` as long as it starts `taxsvc:2.3`.

Do you want a rule that ties the image in `TestTaxExemptContract` to the `taxsvc` version we run? Your notes don't state that decision, so I left it out. It would make a version change run the contract test against the new image. You can add it before the record merges; after that it needs a new record.

## Request 2

### File: docs/adr/0001-browser-upload-of-boxes.md

````markdown
# Upload boxes from the browser extension with the parallelism, token use, and retries of `scan-push`

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push`. They want to upload from the browser, so a
browser extension for Chrome and Firefox takes over the whole flow.

A box of documents is about 400 pages and takes about 25 minutes with `scan-push`, which sends 12 pages at a time. That
fills the line of a branch archive. `scan-push` gets a session token at the start of a box and uses it to the end.

The intake service belongs to another team and lives in another repository. It reports progress over a WebSocket. When it
has no free slot, it refuses the WebSocket upgrade with HTTP 429.

A browser limits some things that a command-line tool controls itself:

- The browser `WebSocket` API does not give a script the HTTP status of a refused upgrade
  ([WHATWG WebSockets Standard](https://websockets.spec.whatwg.org/)). The script sees an error and close code 1006.
- Over HTTP/1.1, Chrome and Firefox by default open at most 6 connections to one host for HTTP requests.

## Decision

We will have the browser extension upload each box to `https://intake.example.org` with the same parallelism, token use,
and handling of a refused progress connection as `scan-push`.

### Rules

#### Upload

- **R1** (`upload`). While 12 or more pages of a box are waiting or being sent, the extension sends 12 pages of that box
  at the same time.
- **R2** (`upload`). The extension gets one session token when it starts a box, uses that token until the box ends, and
  does not renew it.
- **R3** (`upload`, `progress`, `manifest`). The extension sends the requests of the upload flow, including the progress
  WebSocket, to `https://intake.example.org` and to no other host.

#### Progress

- **R4** (`progress`). When the intake service refuses the WebSocket upgrade with HTTP 429, the extension waits 30 seconds
  and tries again. When the service refuses the upgrade in any other way, the extension stops the box and tells the
  archivist to call the help desk.

### Implementation notes

Adds no requirement. The upload code goes into `src/upload`, and the progress code into `src/progress`. A popup closes
when it loses focus, so run a 25-minute upload outside the popup, for example in an extension page opened in a tab.

### Justification

Sending 12 pages at a time fills the line of a branch archive (R1). `scan-push` already uploads a box of about 25 minutes
with one token (R2). HTTP 429 means that the service has no free slot, so a later attempt can succeed (R4).

### Alternatives considered

- **A1. Keep `scan-push` as the only upload client.** Archivists want to upload from the browser.

## Consequences

Negative:

- A box that outlasts the lifetime of its token cannot finish with it (R2).
- R4 sets no limit on the attempts after HTTP 429, so a box can wait as long as the service has no free slot.

## Open points

- **O1.** How does the extension get the HTTP status of a refused upgrade? The answers under consideration:
  - The extension reads it through the `webRequest` API. This needs more permissions in the manifest, and we have not
    tested whether Chrome and Firefox both report the status there.
  - The intake service accepts the upgrade and then closes the WebSocket with a close code that means "no free slot".
    This changes the service and R4.
  - The extension treats every refusal alike. This changes R4.

  @scan-lead decides, together with @intake-owner for a change to the service. Affects R4.
- **O2.** Does `https://intake.example.org` accept HTTP/2 or HTTP/3? If it does, the 6-connection limit of HTTP/1.1 does
  not apply, and R1 can stay. If it does not, either the service enables one of them, or R1 drops to 6 pages. @intake-owner
  answers the question, and @scan-lead decides. Affects R1.
````

### Message to the user

I left the record as `Proposed`, not accepted, because two rules copy `scan-push` behavior that a browser may not be able to reproduce. An accepted record can't have its rules edited later.

- **`ADR-0001 O1` (HTTP 429):** the browser `WebSocket` API hides the status of a refused upgrade, so the extension can't use it to tell a 429 from any other refusal. A short test of `webRequest` in both browsers would show whether `ADR-0001 R4` can stay as written.
- **`ADR-0001 O2` (12 pages at a time):** over HTTP/1.1, only 6 uploads would run at once. Can @intake-owner confirm that `intake.example.org` accepts HTTP/2 or HTTP/3?

Both browser limits come from my own knowledge; I couldn't test them or open the standard. Once both points are settled, remove them, set the status to `Accepted`, and add the date. If @scan-lead's sign-off of 2026-12-16 still covers the final rules, use that date; if a rule changes, get a new sign-off.

## Request 3

### File: docs/adr/0001-nightly-stock-list-format.md

````markdown
# Write the nightly stock list with the `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A nightly Python job writes the stock list. The code used to join the fields with commas itself, and a product name with a
comma in it pushed the price into the wrong column.

People compare the lists of two nights line by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku` in
ascending order.

### Rules

#### Stock list

- **R1** (`export`). The stock list is written with the `csv` module of Python's standard library.
- **R2** (`export`). The rows of the stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Implementation notes

Adds no requirement. The list is written in `stock/export.py`.

### Justification

The `csv` module quotes a field that contains a comma, so a product name stays in its column (R1). A fixed row order lets
two nights be compared line by line (R2).

### Alternatives considered

- **A1. Join the fields with commas in our own code.** This was the earlier approach. A product name with a comma moved
  the price into the wrong column. Rejected by R1.

## Consequences

Negative:

- A consumer that splits each line at every comma reads a quoted product name wrongly (R1). It has to parse the file as
  CSV.
````

### Message to the user

I wrote the record as `Accepted`, dated 2026-12-10.
