## Request 1

### File: docs/adr/0001-tax-exempt-response-from-taxsvc.md

````markdown
# Treat an `EXEMPT` response from `taxsvc` as no tax, and print `Tax exempt` under the line

## Status

Accepted

### Date

2026-12-14

## Context

The invoice worker requests the tax of each invoice line from `taxsvc`, a product of another company. We run `taxsvc`
2.3. The tax office wants to see the words `Tax exempt` on a line that is delivered to an exempt jurisdiction.

In October 2026, the vendor's sandbox ran a preview of 2.4 for a day. It returned `{"status":"OK","rate":0}` for an
exempt jurisdiction. Our test invoices got a line with 0 % tax and without the words, CI passed, and the accountant found
the error a week later.

### Premises

- **P1** (R1). For a delivery to an exempt jurisdiction, `taxsvc` 2.3 returns an exempt response, as the
  [vendor's API reference for 2.3](https://docs.taxsvc.example/v2.3/rates#exempt) documents. If a later version returns
  a rate of 0 instead, as the 2.4 preview did, R1 does not apply. The line then gets 0 % tax under R2 and no
  `Tax exempt`.

## Decision

We will decide the tax of each invoice line from the response of `taxsvc`, and hold back an invoice when the response
gives neither a rate nor an exemption.

### Terms

- **exempt response**: a response of `taxsvc` with HTTP status 200, the body field `status` equal to `EXEMPT`, and no
  `rate`.
- **rate response**: a response of `taxsvc` that has a `rate`.

### Rules

#### Tax of an invoice line

- **R1** (`internal/tax`, `internal/invoice`). On an exempt response, the worker puts no tax on the line and prints
  `Tax exempt` under it.
- **R2** (`internal/tax`, `internal/invoice`). On a rate response, the worker applies the rate to the line.
- **R3** (`internal/tax`, `internal/invoice`). On any outcome of a tax request other than an exempt response or a rate
  response, the worker holds the invoice back for a clerk.

### Confirmation

- **R1**: `TestTaxExemptMock` serves `{"status":"EXEMPT"}` from an HTTP server in the test process. It checks that the
  invoice line has no tax and has `Tax exempt` under it.
- **P1**: `TestTaxExemptContract` runs in CI against the vendor's container image `taxsvc:2.3`. It requests the rate of
  an exempt jurisdiction and checks the status and the body of the response.

### Implementation notes

Adds no requirement. When you upgrade `taxsvc`, move the image tag in `TestTaxExemptContract` to the new version in the
same change, so that the test checks P1 on the version you are about to run.

## Consequences

Negative:

- CI checks P1 only on the image that `TestTaxExemptContract` starts. If the running `taxsvc` moves to another version
  and the test stays on `taxsvc:2.3`, CI passes even though P1 may no longer hold.
````

### Message to the user

I wrote ADR-0001 as `Accepted`, dated 2026-12-14.

- **The vendor behavior is a premise (ADR-0001 P1).** `TestTaxExemptMock` confirms how the worker handles the response, and only `TestTaxExemptContract` checks what `taxsvc` 2.3 returns.
- **Upgrades are the remaining risk.** A response like the one from the 2.4 preview is a valid rate response, so ADR-0001 R2 applies 0 % without the words. The contract test catches this only after its image tag moves to the new version.
- **No response counts as "anything else".** I read ADR-0001 R3 as covering timeouts and connection errors too.
- **Missing checks.** Your notes name no test for ADR-0001 R2 or ADR-0001 R3, so **Confirmation** has no entry for them.

## Request 2

### File: docs/adr/0001-upload-boxes-from-a-browser-extension.md

````markdown
# Upload a box from the browser extension with 12 parallel pages, one session token, and a retry on HTTP 429

## Status

Proposed

## Context

Archivists upload scanned pages with the command-line tool `scan-push` and want to do it from the browser. A browser
extension for Chrome and Firefox is to take over the whole flow.

A box of documents is about 400 pages, and `scan-push` uploads it in about 25 minutes. It sends 12 pages at a time, which
fills the line of a branch archive. The intake service, which the team of @intake-owner maintains in another repository,
reports progress over a WebSocket and refuses the upgrade when it has no free slot.

### Premises

- **P1** (R4). The intake service refuses the WebSocket upgrade with HTTP 429 when it has no free slot, and the extension
  can read that status. `scan-push` relies on the first part. The second part is unverified: the
  [WebSocket API](https://websockets.spec.whatwg.org/) does not give a script the HTTP status of a failed upgrade (O1).
  Without the status, the extension cannot tell a full service from any other refusal.
- **P2** (R2). Chrome and Firefox can have 12 page uploads to the intake host in flight at once. Over HTTP/1.1, both
  browsers open at most 6 connections to a host, so 6 uploads run and the rest wait. The HTTP version of the intake host
  is unverified (O2).
- **P3** (R3). A session token stays valid for as long as a box takes. `scan-push` uses one token for a box of about 25
  minutes on `https://intake.example.org`. If the token expires sooner, the rest of the box fails to upload.

## Decision

We will move the whole upload flow into a browser extension that keeps the upload parallelism, the token use, and the
handling of a refused progress connection that `scan-push` has.

### Terms

- **intake host**: `intake.example.org`.
- **box**: the pages that an archivist uploads from one box of documents.

### Rules

#### Connections

- **R1** (`src/upload`, `src/progress`, manifest). The extension connects only to the intake host, over HTTPS or secure
  WebSocket.

#### Upload

- **R2** (`src/upload`). The extension uploads 12 pages of a box in parallel while at least 12 pages remain, and never
  more than 12.
- **R3** (`src/upload`). The extension gets one session token at the start of a box and uses it to the end of that box,
  with no renewal.

#### Progress

- **R4** (`src/progress`). When the WebSocket upgrade for the progress of a box is refused with HTTP 429, the extension
  waits 30 seconds and tries again. On any other refusal of that upgrade, the extension stops the box and tells the
  archivist to call the help desk.

### Implementation notes

Adds no requirement. Run the upload in an extension page that stays open, such as a tab. A popup closes when it loses
focus, and the browser can stop an idle background script.

### Justification

Twelve parallel uploads fill the line of a branch archive (R2).

## Consequences

Negative:

- A box that waits for a free slot has no retry limit in R4, and the wait adds to the age of its session token (P3).

## Open points

- **O1.** How does the extension learn that a refused upgrade was HTTP 429 (P1, R4)? @scan-lead decides, with
  @intake-owner for any change to the service. The answers under consideration:
  - The extension reads the status of the upgrade request through the `webRequest` API. This needs a test in Chrome and
    Firefox against a refused upgrade, and the permissions for that API.
  - The intake service accepts the upgrade and then closes the WebSocket with a close code that means "no free slot".
    This changes R4, and `scan-push` has to keep working.
  - The extension retries every refused upgrade after 30 seconds. This changes R4, and an archivist is no longer told to
    call the help desk for other refusals.
- **O2.** Does the intake host accept uploads over HTTP/2 or HTTP/3 (P2, R2)? @intake-owner verifies it, and a test
  upload from each browser that shows 12 requests in flight resolves it. If the host supports only HTTP/1.1, @scan-lead
  decides between enabling HTTP/2 on the host and lowering the number in R2 to 6. With 6, a box may take longer than 25
  minutes, which affects P3.
````

### Message to the user

I left ADR-0001 as `Proposed`, although you asked for `Accepted`. Two things that @scan-lead signed off may not work in a browser, and an accepted record can't be edited to change its rules.

1. **The 429 retry (ADR-0001 R4).** The browser `WebSocket` API doesn't expose the HTTP status of a failed upgrade. Code written like `scan-push` can't tell "no free slot" from any other refusal. The `webRequest` API may provide the status, but I haven't verified that for a refused upgrade.
2. **12 pages at a time (ADR-0001 R2).** If `intake.example.org` serves only HTTP/1.1, Chrome and Firefox run 6 uploads at once, not 12.

Questions for you:

- **For @scan-lead:** which answer to ADR-0001 O1 do you want? I would try `webRequest` first, because it needs no change to the intake service.
- **For @intake-owner:** does the host serve uploads over HTTP/2 or HTTP/3?

Once both are settled, I can set the status to `Accepted`. If the answers leave the rules as they are, the date can be 2026-12-16. If a rule changes, @scan-lead needs to sign off again, and the record takes that date.

The repository has no tests yet, so the record has no **Confirmation** section.

## Request 3

### File: docs/adr/0001-write-stock-list-with-csv-module.md

````markdown
# Write the nightly stock list with Python's `csv` module, with rows sorted by `sku`

## Status

Accepted

### Date

2026-12-10

## Context

A Python job writes the nightly stock list. The job used to join the fields with commas itself, and a product name that
contained a comma pushed the price into the wrong column. People compare the lists of two nights line by line.

## Decision

We will write the nightly stock list with the [`csv` module](https://docs.python.org/3/library/csv.html) of Python's
standard library, in a stable row order.

### Rules

#### Format of the stock list

- **R1** (`stock`). The job writes the rows of the stock list with the `csv` module of Python's standard library.
- **R2** (`stock`). The rows of the stock list are sorted by `sku`, ascending.

### Confirmation

- **R2**: `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the
  order of its rows.

### Justification

A stable order lets the lists of two nights be compared line by line (R2).

### Alternatives considered

- **A1. Join the fields with commas in the job's own code.** This was the earlier approach, and a comma in a product name
  shifted the columns. Rejected by R1.

## Consequences
````

### Message to the user

I wrote ADR-0001 as `Accepted`, dated 2026-12-10.

Your notes name no test for ADR-0001 R1, so **Confirmation** covers only ADR-0001 R2. A test that exports a product name containing a comma and reads the file back with `csv.reader` would catch the original bug. It would not prove that the job writes with the `csv` module.
