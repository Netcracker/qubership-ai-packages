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

`catalog-worker` queries `searchd` (v3.4) to resolve catalog indexes. A 404 can come either from a deleted index or
from a transient gateway error.

## Decision

We will treat an HTTP 404 from `searchd` as a deleted index only when its JSON body contains
`"code": "INDEX_NOT_FOUND"`, and treat any other 404 body as a transient error.

### Rules

#### Index lookup responses

- **R1** (`search`). When `searchd` returns HTTP 404 with JSON body `"code": "INDEX_NOT_FOUND"`, `catalog-worker`
  removes the local index pointer.
- **R2** (`search`). When `searchd` returns HTTP 404 without `"code": "INDEX_NOT_FOUND"`, `catalog-worker` retries the
  lookup and returns HTTP 503 with reason code `SEARCH_UNAVAILABLE` once retries are exhausted.

### Premises

- **P1** (R1, R2). `searchd` v3.4 returns HTTP 404 with `{"code": "INDEX_NOT_FOUND"}` for a deleted index (source:
  `searchd` v3.4 documentation). When a later release changes that body, deleted-index lookups are retried and fail with
  HTTP 503 `SEARCH_UNAVAILABLE` instead of removing the local pointer.

### Confirmation

- **R1**: `TestLookupIndexDeletedFake` in `internal/search/client_test.go`.
- **P1**: `TestSearchdDeletedIndexContract` in `test/contract/searchd_test.go`, run against the deployed
  `ghcr.io/example/searchd` container image on every dependency update.

### Justification

Matching the explicit error code prevents transient proxy 404 responses from deleting local pointers (R1, R2), relying
on P1.

## Consequences

Negative:

- If `searchd` changes its deleted-index payload, deleted indexes report `SEARCH_UNAVAILABLE` instead of clearing the
  local pointer until the client is updated.
````

### Message to the user

Drafted ADR-0005 as `Proposed`. `P1` records the `searchd` 404 body premise and links it to
`TestSearchdDeletedIndexContract` under **Confirmation**, leaving `TestLookupIndexDeletedFake` as confirmation for `R1`
only.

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

The team is porting batch document uploads from a CLI tool into the browser extension under `extension/src/`.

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

- **P1** (R1). The target browser runtime allows at least 16 concurrent WebSocket connections to one host and port.
  When the runtime caps connections lower, uploads queue or fail to open.
- **P2** (R2). The active session bearer token stays valid for at least 20 minutes. When the token TTL is shorter,
  long-running batches fail authentication mid-upload.
- **P3** (R3). The browser `WebSocket` error event exposes the HTTP 429 handshake status code to extension scripts.
  When the API hides the HTTP status code, R3 cannot distinguish rate limits from other failures and never triggers the
  30-second backoff.

## Consequences

Negative:

- Concurrent uploads and 20-minute batches depend on target browser and token limits (P1, P2, P3).

## Open points

- **O1.** Verify **P1** (R1): cite the target browser specification or measure concurrent per-origin WebSocket
  connections in the target runtime. Decided by `@example-ext-lead`.
- **O2.** Verify **P2** (R2): cite the session bearer token TTL specification or measure token expiry in the target
  runtime. Decided by `@example-ext-lead`.
- **O3.** Verify **P3** (R3): cite the browser `WebSocket` specification or run a target-runtime probe showing whether
  HTTP 429 is exposed on handshake rejection. Decided by `@example-ext-lead`.
````

### Message to the user

Drafted ADR-0005 with status `Proposed` instead of `Accepted`: unverified target-runtime premises `P1`, `P2`, and `P3`
remain in **Open points** (`O1` to `O3`) and block acceptance until a specification is cited or a target-runtime check
verifies them. No **Confirmation** entries were added because no tests exist yet.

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

`catalog-worker` exports catalog items as CSV files under `internal/export/`.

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
````

### Message to the user

Drafted ADR-0005 and set its status to `Accepted` with date `2026-12-10`: there are no open points and no external or
runtime premises.
