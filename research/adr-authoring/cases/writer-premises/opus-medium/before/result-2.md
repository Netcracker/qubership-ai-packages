## Request 1

### File: docs/adr/0001-tax-exempt-lines-from-taxsvc.md

````markdown
# Print `Tax exempt` on the `EXEMPT` answer of `taxsvc`, and hold an invoice on an unknown answer

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests the tax of each invoice line from `taxsvc`, a product of another company. We run
`taxsvc` 2.3.

For a delivery to an exempt jurisdiction, `taxsvc` 2.3 answers HTTP 200 with the body `{"status":"EXEMPT"}` and no
`rate`. The vendor documents this answer in the
[API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt).

The tax office wants to see the words `Tax exempt` on an exempt line.

The vendor can change the answer in a later version. In October 2026, the vendor's sandbox ran a preview of 2.4 for a
day and answered `{"status":"OK","rate":0}` for an exempt jurisdiction. Our test invoices got a line with 0 % tax and
without the words. CI was green, and the accountant noticed the missing words a week later.

## Decision

We will treat the `EXEMPT` answer of `taxsvc` 2.3 as an exemption that the invoice line shows in words, apply a `rate`
where the answer has one, and hold the invoice for a clerk in every other case.

### Rules

#### Answers of the tax service

- **R1** (`tax`, `invoice`). When `taxsvc` answers HTTP 200 with the status `EXEMPT` and no `rate`, the worker puts no
  tax on the invoice line and prints `Tax exempt` under it.
- **R2** (`tax`, `invoice`). When the answer of `taxsvc` has a `rate`, the worker applies that rate to the invoice line.
- **R3** (`tax`, `invoice`). When a request to `taxsvc` ends in any way that neither R1 nor R2 describes, such as an
  error status or no answer, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: two tests cover the two sides of the rule.
  - `TestTaxExemptMock` checks the worker. It starts an HTTP server in the test process that answers
    `{"status":"EXEMPT"}`, and fails when the invoice line has tax or lacks the words `Tax exempt`. It stays green when
    the vendor changes the answer, because the test itself supplies the answer.
  - `TestTaxExemptContract` checks the vendor's answer. It runs in CI, starts the container image `taxsvc:2.3`, requests
    the rate of an exempt jurisdiction, and checks the status and the body of the answer. It covers only the version of
    the image it starts.

### Implementation notes

Adds no requirement. Before moving to another version of `taxsvc`, run `TestTaxExemptContract` against the image of that
version. A failure shows that the exempt answer has changed before any invoice depends on it.

### Justification

The words come from the answer's status because the 2.3 answer for an exempt jurisdiction has no `rate`, and the tax
office wants to see them (R1). An answer that the worker does not recognize gives no basis for the tax on a line, so a
clerk decides instead (R3).

### Alternatives considered

- **A1. Put no tax on the line whenever the answer has no `rate`.** Rejected by R3: an error answer has no `rate`
  either, so a taxable line would go out without tax.

## Consequences

Negative:

- A clerk has to handle every invoice for which `taxsvc` fails or gives an unknown answer (R3). In return, no such
  invoice goes out with a guessed tax.
- The worker recognizes an exemption only by the answer that 2.3 gives. If a later version answered as the October
  preview did, R2 would apply: the line would get 0 % tax without the words, and the invoice would not be held.
````

### Message to the user

I wrote the record as `docs/adr/0001-tax-exempt-lines-from-taxsvc.md`, with the status `Accepted` and the date 2026-12-14.

**The October failure can happen again under the rules as signed off.** An answer of `{"status":"OK","rate":0}` has a `rate`, so ADR-0001 R2 applies it, and nothing holds the invoice. `TestTaxExemptMock` can't detect this, because it supplies the answer itself. `TestTaxExemptContract` can, but only once it starts the image of the new version. The record lists this under **Negative** and recommends running the contract test before an upgrade.

Do you want a rule that closes the gap? I added none, because the notes don't decide it. It needs the agreement of @invoice-lead, and once this record merges it needs a new record. The options are:

- **Tie the versions:** `taxsvc` is upgraded only together with the image that `TestTaxExemptContract` starts. I recommend this one, because it detects any change to the exempt answer.
- **Hold a zero rate:** the worker holds an invoice when the `rate` is 0. This also works when the vendor changes the service without notice, but it sends any legitimate zero rate to a clerk.

Two more things to check:

- Your notes name no test for ADR-0001 R2 or ADR-0001 R3, so neither has an entry under **Confirmation**.
- Your notes list no rejected alternatives. A1 and the reason for ADR-0001 R3 are my inference, so please correct them if the team argued differently.

## Request 2

### File: docs/adr/0001-upload-boxes-from-the-browser-extension.md

````markdown
# Upload a box from the browser extension the way `scan-push` does

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push`, and they want to do it from the browser. The
browser extension runs in Chrome and Firefox. The intake service lives in another repository and belongs to the team of
@intake-owner. All traffic goes to one host, `https://intake.example.org`.

A box of documents is about 400 pages. With `scan-push`, a box takes about 25 minutes:

- `scan-push` sends 12 pages at a time, which fills the line of a branch archive.
- It gets a session token at the start of a box and uses it to the end.
- The intake service reports progress over a WebSocket. When it has no free slot, it refuses the WebSocket upgrade with
  HTTP 429. `scan-push` then waits 30 seconds and tries again. On any other refusal, it stops the box and tells the
  archivist to call the help desk.

A browser limits an extension in ways that do not apply to a command-line tool:

- The `WebSocket` API does not expose the HTTP status of a refused upgrade. The script gets an `error` event and a
  `close` event with the code 1006, whether the service refused with 429, refused with another status, or could not be
  reached. The [WebSockets Standard](https://websockets.spec.whatwg.org/) forbids browsers to let a script distinguish
  these failures.
- Over HTTP/1.1, Chrome and Firefox open at most 6 connections to one host by default, and further requests wait in a
  queue. Over HTTP/2, requests share one connection, and this limit does not apply.

## Decision

We will build the whole upload of a box into the browser extension, with the concurrency, the session token handling,
and the reaction to a refused progress connection that `scan-push` has.

### Rules

#### Upload

- **R1** (`upload`). The extension uploads 12 pages of a box at a time, and fewer only when fewer pages of the box
  remain.
- **R2** (`upload`). The extension gets one session token at the start of a box, uses it to the end of the box, and does
  not renew it in between.

#### Progress

- **R3** (`progress`). When the intake service refuses the WebSocket upgrade with HTTP 429, the extension waits 30
  seconds and tries the upgrade again.
- **R4** (`progress`, `upload`). When the intake service refuses the WebSocket upgrade with any status other than HTTP
  429, the extension stops the box and tells the archivist to call the help desk.

### Implementation notes

Adds no requirement. Run a box in an extension page that is open in its own tab. The popup closes when it loses focus,
and a browser can stop an idle background script, which would lose a token held only in memory.

### Justification

Twelve pages at a time fill the line of a branch archive (R1). A refusal with 429 means that no slot is free, so a later
attempt can succeed, while any other refusal needs the help desk (R3, R4). For the token, the extension follows what
`scan-push` does with the same service (R2).

### Alternatives considered

- **A1. Keep `scan-push` as the only way to upload a box.** Archivists want to upload from the browser.

## Consequences

Negative:

- The upload flow exists in two clients, so a change to the intake service that affects the flow has to be made in both.
  In return, archivists can upload a box without the command line.

## Open points

- **O1.** How does the extension learn that a refusal was HTTP 429? The `WebSocket` API does not expose the status, so
  R3 and R4 cannot be met with that API alone. @scan-lead decides, together with @intake-owner for the answers that
  change the service. Affects R3 and R4. The answers under consideration:
  - The extension reads the status of the upgrade request through the `webRequest` extension API. This needs the
    `webRequest` permission and a trial in both browsers.
  - The service accepts the upgrade and then closes the WebSocket with a close code of its own for "no free slot", which
    a script can read. R3 and R4 then name close codes instead of HTTP statuses.
  - The service reports a free slot over an ordinary HTTP request, whose status a script can read, and the extension
    sends that request before it opens the WebSocket. R3 and R4 then name that request.
  - The extension treats every refusal alike. One rule then replaces R3 and R4.
- **O2.** Can the extension have 12 uploads in progress at once? Over HTTP/1.1, only 6 of them would run. @intake-owner
  knows which HTTP version `https://intake.example.org` serves, and @scan-lead decides. Affects R1. The answers under
  consideration:
  - The host serves HTTP/2, now or after a change, and R1 stays.
  - The host stays on HTTP/1.1, and R1 takes a number of at most 6. A trial from a branch archive shows whether that
    fills the line.
  - The service accepts several pages in one request, and R1 states how many pages a request carries.
- **O3.** Does a session token last for a whole box that the extension uploads? A box takes longer than 25 minutes if
  fewer pages run at a time (O2). @intake-owner knows the lifetime of a token, and @scan-lead decides. Affects R2. The
  answers under consideration:
  - The lifetime covers the slowest box, and R2 stays.
  - The service issues tokens with a longer lifetime, and R2 stays.
  - The extension renews the token or gets a new one within a box, and R2 changes.
````

### Message to the user

I wrote the record as `docs/adr/0001-upload-boxes-from-the-browser-extension.md`, but **left it as `Proposed` despite the sign-off by @scan-lead**. Parts of the `scan-push` flow may not work in a browser, and one can't work as written. Three open points block acceptance:

1. **HTTP 429 is invisible to the extension (ADR-0001 O1).** The browser's `WebSocket` API doesn't expose the status of a refused upgrade. The extension therefore can't tell "no free slot, wait 30 seconds" from "stop and call the help desk".
2. **12 pages at a time may become 6 (ADR-0001 O2).** Chrome and Firefox open at most 6 HTTP/1.1 connections to one host by default. With HTTP/2 this limit doesn't apply.
3. **The token may expire during a box (ADR-0001 O3).** The notes don't give its lifetime. If only 6 pages run at a time, a box could take well over 25 minutes.

Questions for @intake-owner:

- Can the service signal "no free slot" in a way a browser script can read, such as accepting the WebSocket and closing it with a dedicated code?
- Does `https://intake.example.org` serve HTTP/2?
- How long does a session token last?
- How does `scan-push` send the token when it opens the WebSocket? The browser API can't set an `Authorization` header there, so if the service expects one, that needs another open point.

Question for @scan-lead: which answer do you choose for each open point? For ADR-0001 O1 I recommend the dedicated close code. It needs no extra browser permission and should work the same in both browsers, but it does need a change to the service, and `scan-push` would have to handle it too.

The browser limits come from my general knowledge, and I haven't tested them against your service. Before anyone builds `src/upload` and `src/progress`, I suggest a small trial in both browsers that provokes a 429 and starts 12 uploads. Once the three points are settled, the rules can be updated, and the record can become `Accepted` with the date of that sign-off.

There is no **Confirmation** section, because the repository has no tests yet.

## Request 3

### File: docs/adr/0001-write-the-stock-list-with-the-csv-module.md

````markdown
# Write the nightly stock list with Python's `csv` module, sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A nightly job writes the stock list as comma-separated values. The code used to join the fields with commas itself, and
a product name with a comma in it pushed the price into the wrong column.

The `csv` module of Python's standard library quotes a field that contains the delimiter, as its
[documentation](https://docs.python.org/3/library/csv.html) describes.

The lists of two nights are compared line by line.

## Decision

We will write the nightly stock list with the `csv` module of Python's standard library, with its rows sorted by `sku`.

### Rules

#### Stock list

- **R1** (`export`). The job writes every row of the stock list with the `csv` module of Python's standard library.
- **R2** (`export`). The product rows of the stock list are in ascending order of `sku`.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

The `csv` module keeps a product name with a comma in one column, so the price stays in its own (R1). A fixed order
keeps a product that is on both lists from showing up as a difference only because it moved (R2).

### Alternatives considered

- **A1. Join the fields with commas in our own code.** Rejected by R1: the code did this before, and a product name with
  a comma in it pushed the price into the wrong column.

## Consequences

Negative:

- A program that reads the list has to parse CSV quoting, because splitting a line at its commas breaks a quoted field
  (R1). In return, a product name can contain a comma.
````

### Message to the user

I wrote the record as `docs/adr/0001-write-the-stock-list-with-the-csv-module.md`, with the status `Accepted` and the date 2026-12-10. It has no open points.

Your notes name no test for ADR-0001 R1, so it has no entry under **Confirmation**. I suggest a test that writes a product with a comma in its name, reads the list back with `csv.reader`, and checks that the price is in its own column. The accepted record can gain that entry when the test lands.

The cost under **Negative** is my inference, not from your notes: anything that reads the list by splitting lines at commas has to switch to a CSV parser.
