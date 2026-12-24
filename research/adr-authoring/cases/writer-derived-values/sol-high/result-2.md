### File: docs/adr/0001-limit-file-uploads.md

````markdown
# Reject uploads that exceed the configured size limit before storing the body

## Status

Proposed

## Context

`internal/upload` handles `POST /files`. The service reads integer settings from environment variables at startup.
`internal/config` uses `strconv.ParseInt(value, 10, 32)` and stores each result in an `int32`.

## Decision

We will set the upload size limit through `UPLOAD_MAX_MB`, stop startup if the value is invalid, and reject uploads
that exceed the limit before storing the body.

### Terms

- **MB** means `<bytes per MB>` bytes (O1).
- **Upload size** means the number of bytes in the file submitted to `POST /files`.
- **Stop startup** means the service exits before serving any request.

### Rules

#### Upload size limit

- **R1** (`internal/config`, `main`). If `UPLOAD_MAX_MB` is unset, the service uses a limit of 25 MB
  (`<default limit in bytes>` bytes). If set, `UPLOAD_MAX_MB` specifies the limit in whole MB. The service stops
  startup if the value is malformed or outside the range of the setting's integer type.

#### Upload rejection

- **R2** (`internal/upload`). If the upload size exceeds the limit, the `POST /files` handler returns HTTP 413
  before storing any part of the body.
- **R3** (`internal/upload`). For each upload rejected under R2, the handler logs the upload size and the limit
  in MB at `info` level. The message follows the format `file too large: got <n> MB, limit <m> MB` (O2).

### Implementation notes

Adds no requirement. For R2, compare the upload size and the limit in bytes. Use `int64` for the conversion so
that multiplying the configured value by the number of bytes per MB cannot overflow an `int32`.

### Justification

Checking the size before storage keeps a rejected upload from leaving a partial file in the object store (R2).
Reporting both sizes lets an operator compare the rejected upload with the configured limit (R3).

## Open points

- **O1.** The platform team needs to confirm whether `UPLOAD_MAX_MB` uses 1000000 bytes per MB or 1048576 bytes
  per MB. The default in R1 is 25000000 bytes in the first case and 26214400 bytes in the second. The choice
  affects R1, R2, and R3.
- **O2.** The platform team needs to confirm whether a program matches the exact log text in R3. If so, the
  format is part of the contract. Otherwise, the contract covers the level and the two sizes.
````

### Message to the user

The platform team approved the decision. ADR-0001 remains **Proposed** pending two answers from `@media-lead` and the platform team.

- Does `UPLOAD_MAX_MB` use 1000000 or 1048576 bytes per MB?
- Does any program match `file too large: got <n> MB, limit <m> MB` exactly, or can the wording vary?

I’d document the maximum of `2147483647` MB on a service limits page. It comes from the `int32` representation. The ADR covers what happens when the value exceeds that range.

I’d give two decisions their own records because each applies beyond uploads.

- **Report all invalid settings in one startup error.** `loadSettings` returns one error identifying every invalid setting. `main` logs it at `error` level before exiting.
- **Run integration tests against MinIO.** Replace the in-memory fake in `test/integration` with a MinIO container so the tests exercise an S3 API.

The two planned CI tests belong under **Confirmation** once they exist. One checks HTTP 413 for a file one byte over the limit. The other checks that the service exits before serving requests with `UPLOAD_MAX_MB=abc`.
