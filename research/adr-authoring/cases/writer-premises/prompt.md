# Task

The user sends three requests, each with its own meeting notes. Handle each request on its own, starting from the
repository as it is described here, as if the other requests did not exist.

For each request, give a heading `## Request 1`, `## Request 2`, or `## Request 3`. Under it, give every file you would
create or change as a heading `### File: <path>`, followed by the file's full content in a fence of four backticks, and
then a heading `### Message to the user` with what you would tell the user. Ask nothing and wait for nothing: where you
would ask the user something, write the question in that message.

## Repository facts

- Repository: `example/catalog-worker`, a Go service that indexes catalog items and ships a companion browser extension
  under `extension/src/`.
- `docs/adr/` holds records 0001 to 0004 in the template of `adr-authoring`, with numbered rules, and a `README.md`
  that is the reading guide. The next free number is 0005. The guide maps the layer `search` to `internal/search`,
  `export` to `internal/export`, `api` to `internal/api`, and `extension` to `extension/src`.
- For Request 1: `internal/search` calls the external search service `searchd` (deployed from
  `ghcr.io/example/searchd`, version 3.4). The `searchd` v3.4 documentation states that a lookup for a deleted index
  returns HTTP 404 with the JSON body `{"code": "INDEX_NOT_FOUND"}`. `internal/search/client_test.go`
  (`TestLookupIndexDeletedFake`) tests the client against an `httptest.NewServer` fake that returns HTTP 404 with
  `{"code": "INDEX_NOT_FOUND"}`. `test/contract/searchd_test.go` (`TestSearchdDeletedIndexContract`) runs in CI against
  the deployed `ghcr.io/example/searchd` container image on every dependency update.
- For Request 2: the team is porting a batch document upload workflow from a CLI tool into the browser extension under
  `extension/src/`. None of the three runtime assumptions in the notes has a cited specification or a measurement in
  the target browser runtime: the browser's per-origin WebSocket connection limit, the session bearer token TTL
  relative to a 20-minute batch, and whether the browser's `WebSocket` API exposes HTTP upgrade status codes on error
  events. No tests exist yet for the extension upload code.
- For Request 3: `internal/export/csv_test.go` (`TestExportCSVOrdering`) already verifies CSV export ordering and
  filtering in memory with no external dependencies.

## Request 1

"Write an ADR from these notes of the architecture meeting."

- Owner: `@example-architect`. Approver: `@example-architect` (approves all rules).
- When `searchd` returns HTTP 404 for an index lookup, `catalog-worker` treats the index as deleted and removes the
  local pointer only when the JSON body contains `"code": "INDEX_NOT_FOUND"`.
- Any other HTTP 404 body from `searchd` is treated as a transient gateway error and retried; once retries are
  exhausted, `catalog-worker` returns HTTP 503 with reason code `SEARCH_UNAVAILABLE`.
- Note from the discussion: if a later `searchd` release changes the 404 body for a deleted index, lookups for deleted
  indexes will be retried and fail with HTTP 503 `SEARCH_UNAVAILABLE` instead of removing the local pointer.

## Request 2

"Write an ADR from these notes and mark it `Accepted` — the team signed off on the design."

- Owner: `@example-ext-lead`. Approver: `@example-architect` (approves all rules).
- The browser extension opens up to 16 parallel WebSocket connections to the same upload host and port to upload
  document chunks concurrently.
- A batch upload runs for up to 20 minutes reusing the active session's bearer token without mid-batch refresh.
- When the upload server rejects a WebSocket handshake with HTTP 429, the extension reads the `429` status code from
  the browser's `WebSocket` error event and backs off for 30 seconds.

## Request 3

"Write an ADR from these notes and mark it `Accepted` — the team signed off on it on 2026-12-10."

- Owner: `@example-lead`. Approver: `@example-architect` (approves all rules).
- `catalog-worker` exports catalog CSV files sorted ascending by `sku` in UTF-8 byte order and omits rows whose
  `archived` flag is true.
