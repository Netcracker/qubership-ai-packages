### File: docs/adr/0001-limit-file-uploads-before-storage.md

````markdown
# Limit file uploads before storage

## Status

Proposed

## Context

`media-store` stores files that users upload through `POST /files`. The service reads its settings from environment
variables at startup. A malformed upload limit leaves the service without a reliable way to decide which files to store.

## Decision

We will validate the upload limit at startup and refuse files that exceed it before writing any part of the file to
the object store.

### Terms

- **File size** means the number of bytes in the uploaded file, excluding HTTP headers and any multipart framing.
- **MB** means 1000000 bytes.
- **Upload limit** means the maximum file size in MB that the service uses for `POST /files` under R1.
- **Invalid setting** means an environment setting whose value fails the service's validation for that setting.
  R1 defines the invalid values of `UPLOAD_MAX_MB`.

### Rules

#### Startup

- **R1** (`internal/config`). If `UPLOAD_MAX_MB` is unset, the configuration loader sets the upload limit to
  25 MB (25000000 bytes). If set, `UPLOAD_MAX_MB` specifies the upload limit as a base-10 integer in MB.
  The loader reports `UPLOAD_MAX_MB` as invalid if the value is malformed or outside the range of the setting's type.
- **R2** (`internal/config`). If startup validation finds any invalid settings, the configuration loader returns one
  error that names every invalid setting.
- **R3** (`main`). If the configuration loader returns an error at startup, `main` logs the error at `error` level
  and exits before serving any requests.

#### Uploads

- **R4** (`internal/upload`). If the file size in `POST /files` exceeds the upload limit, the handler returns
  HTTP 413 without writing any part of the file to the object store.
- **R5** (`internal/upload`). When the handler refuses a `POST /files` upload because the file size exceeds the
  upload limit, it logs the file size and the upload limit in MB at `info` level. The message is
  `file too large: got <n> MB, limit <m> MB`, where `<n>` is the file size and `<m>` is the upload limit.

### Implementation notes

Adds no requirement. For R1, `loadSettings` already calls `strconv.ParseInt(value, 10, 32)` for integer settings
and stores the result in an `int32`. Convert the limit to `int64` before multiplying by the number of bytes per MB
for R4. Compare byte counts before rounding any value for R5.

### Justification

Reporting all invalid settings together lets operators correct them in one pass. Stopping at startup prevents the
service from applying an unintended limit (R1, R2, R3).

Checking the file size before storage avoids having to remove a partial object after a refusal (R4). Logging both
sizes lets operators compare the upload with the limit in effect for that request (R5).

## Open points

- **O1.** The platform team needs to confirm whether `UPLOAD_MAX_MB` uses 1000000 or 1048576 bytes per unit.
  R1, R4, and R5 assume 1000000 bytes.
- **O2.** The platform team needs to confirm whether any program matches the exact log text in R5.
  If a program matches it, the wording is part of the interface. Otherwise, the contract covers the level and both
  sizes, and the wording belongs in the code.
````

### Message to the user

The platform team approved the decision, and `@media-lead` owns it. Two open points keep ADR-0001 at `Proposed`.

- For ADR-0001 O1, does `UPLOAD_MAX_MB` mean 1000000 bytes per unit or 1048576 bytes per unit?
- For ADR-0001 O2, does any program match the exact text `file too large: got <n> MB, limit <m> MB`, or is the wording for human readers only?

The maximum of `2147483647` MB comes from the `int32` type. I propose documenting that bound and its type on a service limits page. ADR-0001 R1 refers to the type’s range so the record stays accurate if the type changes.

The two planned CI tests belong in the record’s Confirmation section once they exist. One checks for HTTP 413 at one byte over the limit. The other checks that the service exits at startup with `UPLOAD_MAX_MB=abc`.

Should the move from the in-memory fake to a MinIO container get a separate ADR? It affects all integration tests in `test/integration` and serves a separate goal of exercising a real S3 API.

Should the repository adopt an ADR reading guide and matching agent instructions? That would require every change under the paths the guide covers to end its commit message and pull request description with `Implements` or `Defers` trailers when it delivers or defers a rule.
