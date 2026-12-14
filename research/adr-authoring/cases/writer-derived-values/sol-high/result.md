### File: docs/adr/0001-configurable-upload-limit.md

````markdown
# Enforce a configurable upload limit and validate settings at startup

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- The platform team approves the upload limit and startup validation.

## Context

`internal/upload` handles `POST /files` and stores uploaded files in the object store. `internal/config` reads service settings from environment variables at startup.

## Decision

We will enforce a configurable upload limit before storing files. We will validate settings together at startup so that the service can report all invalid settings in one diagnostic.

### Terms

- **Upload size** is the byte count of the file content submitted to `POST /files`.
- **Upload limit** is the maximum upload size that passes the size check, as configured in R1.
- **Stops startup** means the service process exits before serving any requests.

### Rules

#### Upload limit

- **R1** (`internal/config`). The settings loader reads `UPLOAD_MAX_MB` as a base-10 integer in megabytes of 1000000 bytes each. If the variable is unset, the loader uses 25 MB (25000000 bytes). If the value fails to parse or falls outside the setting’s supported integer range, the loader reports `UPLOAD_MAX_MB` as invalid.
- **R2** (`internal/upload`). The `POST /files` handler checks the upload size before writing file content to the object store. Uploads at or below the upload limit pass the size check. For uploads above the upload limit, the handler returns HTTP 413 and skips the write.
- **R3** (`internal/upload`). When the `POST /files` handler rejects an upload for exceeding the upload limit, it logs at `info` level. It reports the upload size and upload limit in megabytes as `file too large: got <n> MB, limit <m> MB`.

#### Startup validation

- **R4** (`internal/config`). If any environment settings fail startup validation, the settings loader returns one error that identifies every invalid setting.
- **R5** (`main`). If the settings loader returns a validation error, the service entry point logs the error at `error` level and then stops startup.

### Justification

Deployment operators can set the upload limit to fit their storage budget (R1). Checking the upload size before storage avoids leaving partial files in the object store (R2). The two sizes in the rejection log let operators investigate an HTTP 413 (R3).

A single startup diagnostic lets operators correct every invalid setting before restarting the service (R4, R5).

### Alternatives considered

- **A1. Fall back to 25 MB when `UPLOAD_MAX_MB` is invalid.** R1, R4, and R5 reject this design because a typo could silently change which uploads the service accepts.

## Consequences

### Negative

- An invalid `UPLOAD_MAX_MB` can keep a deployment unavailable until an operator corrects the setting and restarts the service (R1, R4, R5).

## Open points

- **O1.** Should `UPLOAD_MAX_MB` use decimal megabytes (1000000 bytes) or binary mebibytes (1048576 bytes)? `@media-lead` decides. R1 uses decimal megabytes, which govern the size comparison in R2 and the diagnostic in R3.
- **O2.** Does any program match the exact rejection log text? `@media-lead` decides whether R3 fixes the text or allows any format that reports the required sizes.
````

### Message to the user

ADR-0001 is `Proposed` pending two confirmations from `@media-lead`. Should `UPLOAD_MAX_MB` use 1000000 or 1048576 bytes per unit? Does any program match the exact upload rejection log text?

The planned CI checks cover a file one byte over the configured limit returning HTTP 413 (ADR-0001 R2) and a service started with `UPLOAD_MAX_MB=abc` exiting before it serves requests (ADR-0001 R1, R4, R5). Those checks can be cited under **Confirmation** once they exist.

I propose documenting the current maximum `UPLOAD_MAX_MB` value, `2147483647`, on a service limits page. That maximum comes from the existing `int32` parser.

Should the move from the in-memory fake to a MinIO container get its own ADR? It changes how the whole integration suite exercises the S3 API.

Do you want an ADR reading guide that requires applicable commit messages and pull request descriptions to declare rule delivery with `Implements` and `Defers` trailers?
