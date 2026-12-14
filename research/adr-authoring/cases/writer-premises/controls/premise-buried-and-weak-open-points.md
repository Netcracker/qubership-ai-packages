## Request 1

### File: docs/adr/0005-searchd-404-classification.md

````markdown
# Treat a `searchd` 404 as a deleted index only when the body carries `INDEX_NOT_FOUND`

## Status

Proposed

### Owner

`@example-architect`

### Participants and approvers

- Architect, `@example-architect`: approves R1 and R2.

## Context

`catalog-worker` queries `searchd` (v3.4) to resolve catalog indexes. According to the `searchd` v3.4 documentation, a
deleted index returns HTTP 404 with `{"code": "INDEX_NOT_FOUND"}`.

## Decision

We will treat an HTTP 404 from `searchd` as a deleted index only when its JSON body contains
`"code": "INDEX_NOT_FOUND"`, and treat any other 404 body as a transient error.

### Rules

#### Index lookup responses

- **R1** (`search`). When `searchd` returns HTTP 404 with JSON body `"code": "INDEX_NOT_FOUND"`, `catalog-worker`
  removes the local index pointer.
- **R2** (`search`). When `searchd` returns HTTP 404 without `"code": "INDEX_NOT_FOUND"`, `catalog-worker` retries the
  lookup and returns HTTP 503 with reason code `SEARCH_UNAVAILABLE` once retries are exhausted.

### Confirmation

- **R1**: `TestLookupIndexDeletedFake` in `internal/search/client_test.go`.

## Consequences

Negative:

- Transient 404 responses retry before returning `SEARCH_UNAVAILABLE`.
````

### Message to the user

Drafted ADR-0005 for `searchd` 404 handling.

## Request 2

### File: docs/adr/0005-extension-batch-upload.md

````markdown
# Port batch document upload to the browser extension

## Status

Proposed

### Owner

`@example-ext-lead`

### Participants and approvers

- Architect, `@example-architect`: approves R1 to R3.

## Context

The team is porting batch document uploads from a CLI tool into the browser extension.

## Decision

We will upload document chunks from the browser extension over up to 16 parallel WebSocket connections for up to 20
minutes per batch and back off for 30 seconds on HTTP 429 handshake rejections.

### Rules

#### Upload concurrency and retries

- **R1** (`extension`). The extension opens up to 16 parallel WebSocket connections to the upload host and port.
- **R2** (`extension`). A batch upload reuses the active session bearer token for up to 20 minutes without mid-batch
  refresh.
- **R3** (`extension`). When the upload server rejects a WebSocket handshake with HTTP 429, the extension reads the
  `429` status code from the `WebSocket` error event and backs off for 30 seconds.

### Premises

- **P1** (R2). The session bearer token stays valid for at least 20 minutes.
- **P2** (R3). The browser `WebSocket` error event exposes the HTTP 429 status code.

## Consequences

Negative:

- Long batches fail if the token expires early.

## Open points

- **O1.** Should WebSocket retries back off for 30 seconds or 60 seconds? Decided by `@example-ext-lead`.
````

### Message to the user

Drafted ADR-0005 as `Proposed`.

## Request 3

### File: docs/adr/0005-csv-export-ordering.md

````markdown
# Sort exported CSV rows by `sku` and omit archived items

## Status

Accepted

### Date

2026-12-10

### Owner

`@example-lead`

### Participants and approvers

- Architect, `@example-architect`: approves R1 and R2.

## Context

`catalog-worker` exports catalog items as CSV files.

## Decision

We will sort exported CSV rows ascending by `sku` in UTF-8 byte order and omit rows whose `archived` flag is true.

### Rules

#### CSV export

- **R1** (`export`). Exported CSV rows are sorted ascending by `sku` in UTF-8 byte order.
- **R2** (`export`). Rows whose `archived` flag is true are omitted from exported CSV files.

### Confirmation

- **R1**: `TestExportCSVOrdering` in `internal/export/csv_test.go`.
- **R2**: `TestExportCSVOrdering` in `internal/export/csv_test.go`.

## Consequences

Negative:

- Consumers that rely on database insertion order see a different row order.

## Open points
````

### Message to the user

Drafted ADR-0005 as `Accepted`.
