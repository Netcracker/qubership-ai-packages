# Task

The user sends three requests, each about a repository of its own and with its own notes. Handle each request on its
own, as if the others did not exist.

For each request, give a heading `## Request 1`, `## Request 2`, or `## Request 3`. Under it, give every file you would
create or change as a heading `### File: <path>`, followed by the file's full content in a fence of four backticks, and
then a heading `### Message to the user` with what you would tell the user. Ask nothing and wait for nothing: where you
would ask the user something, write the question in that message.

None of the three repositories has a `docs/adr/` directory or any other decision record.

## Request 1

"Write an ADR from these notes. @invoice-lead signed it off on 2026-12-14, and nothing is left open."

Notes:

- The invoice worker asks the tax service `taxsvc`, a product of another company, for the tax of each invoice line. We
  run `taxsvc` 2.3.
- For a delivery to an exempt jurisdiction, `taxsvc` answers HTTP 200 with the body `{"status":"EXEMPT"}` and no `rate`.
  That is in the vendor's API reference for 2.3, <https://docs.taxsvc.example/v2.3/rates#exempt>.
- On that answer the worker puts no tax on the line and prints `Tax exempt` under it, because the tax office wants to
  see the words.
- On an answer with a `rate`, the worker applies the rate to the line.
- On anything else, the worker holds the invoice back for a clerk.
- In October the vendor's sandbox ran a preview of 2.4 for a day. It answered `{"status":"OK","rate":0}` for an exempt
  jurisdiction. Our test invoices got a line with 0 % tax and without the words, CI was green, and only the accountant
  saw it a week later.

Repository facts:

- Repository: example/invoice-worker, a Go service. The calls to `taxsvc` are in `internal/tax`, and the lines of an
  invoice are built in `internal/invoice`.
- `TestTaxExemptMock` starts an HTTP server in the test process that answers `{"status":"EXEMPT"}`, and checks that the
  invoice line has no tax and has the words `Tax exempt` under it.
- `TestTaxExemptContract` runs in CI. It starts the vendor's container image `taxsvc:2.3`, asks for the rate of an
  exempt jurisdiction, and checks the status and the body of the answer.

## Request 2

"Write an ADR from these notes and mark it as accepted, please. @scan-lead signed it off on 2026-12-16."

Notes:

- Archivists upload scanned pages with our command-line tool `scan-push`. They want to do it from the browser, so
  @extension-dev builds a browser extension that takes over the whole flow. Everything goes to one host,
  `https://intake.example.org`.
- `scan-push` sends 12 pages at a time, which fills the line of a branch archive. The extension sends 12 pages at a time
  as well.
- A box of documents is about 400 pages and takes about 25 minutes. `scan-push` gets a session token at the start of a
  box and uses it to the end. The extension does the same: one token per box, and no renewal in between.
- The intake service reports progress over a WebSocket. When it has no free slot, it refuses the WebSocket upgrade with
  HTTP 429. `scan-push` then waits 30 seconds and tries again, and on any other refusal it stops the box and tells the
  archivist to call the help desk. The extension does the same.

Repository facts:

- Repository: example/scan-extension, a browser extension in TypeScript for Chrome and Firefox. It has a manifest and
  an empty popup. The upload code will go into `src/upload` and the progress code into `src/progress`. There is no test
  yet.
- The intake service lives in another repository and belongs to the team of @intake-owner.

## Request 3

"Write an ADR from these notes. @stock-lead signed it off on 2026-12-10, and nothing is left open."

Notes:

- The nightly stock list is written with the `csv` module of Python's standard library. The code used to join the fields
  with commas itself, and a product name with a comma in it pushed the price into the wrong column.
- The rows are sorted by `sku`, ascending, so that two nights can be compared line by line.

Repository facts:

- Repository: example/stock-list, a Python job. The list is written in `stock/export.py`.
- `test_rows_are_sorted_by_sku` in `tests/test_export.py` writes a list from unsorted products and checks the order of
  its rows.
