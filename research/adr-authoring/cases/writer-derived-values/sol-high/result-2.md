### File: docs/adr/0001-limit-http-uploads-before-storage.md

````markdown
# Limit HTTP uploads before storage

## Status

Proposed

## Context

`internal/upload` handles `POST /files`. The service stores uploaded files in an object store.
`internal/config` reads integer settings from the environment and stores them as `int32` values.

## Decision

We will set the upload limit through `UPLOAD_MAX_MB` and reject files that exceed it before storing any
part of the request body. The service will stop at startup if it cannot parse the limit.

### Terms

- **Upload size** is the number of bytes in the file submitted to `POST /files`.
- **Upload limit** is the maximum upload size in megabytes (MB). One MB is 1000000 bytes.
- **Stop at startup** means the process exits before serving any HTTP request. The configuration loader
  signals this outcome by returning an error.

### Rules

#### Upload limit

- **R1** (`internal/config`, `main`). At startup, the service uses `UPLOAD_MAX_MB` as the upload limit
  in MB. If the variable is unset, the limit is 25 MB (25000000 bytes). If the value cannot be parsed
  as a base-10 integer in the range of the service's integer settings, the service stops at startup.

#### Oversized uploads

- **R2** (`internal/upload`). If the upload size exceeds the upload limit, the `POST /files` handler
  returns HTTP 413 without writing any part of the request body to the object store.
- **R3** (`internal/upload`). When the `POST /files` handler rejects a file for exceeding the upload
  limit, it logs `file too large: got <n> MB, limit <m> MB` at `info` level. The values `<n>` and `<m>`
  are the upload size and upload limit in MB, respectively.

### Implementation notes

Adds no requirement. For R2, compare the file size and the limit in bytes. Convert the configured
value to `int64` before multiplying by 1000000 to avoid overflow. For a request with no declared
length, read up to one byte beyond the limit before writing to the object store.

### Justification

A byte comparison catches a file that exceeds the limit by one byte even when its size rounds down
to the limit in whole MB (R2). Stopping at startup prevents the service from silently applying the
default when an operator supplies an invalid value (R1).

## Consequences

Negative:

- For uploads of unknown length, the service may need temporary storage for an entire file before
  it can write to the object store. This keeps partial uploads out of the object store (R2).

## Open points

- **O1.** Does any program match the exact log text in R3? The platform team decides whether to
  retain the literal as an interface or require only the log level, reason, upload size, and limit.
- **O2.** Does `UPLOAD_MAX_MB` use 1000000 bytes per MB as proposed, or 1048576 bytes per unit
  (one MiB)? The platform team decides the conversion for R1, R2, and R3.
````

### Message to the user

ADR-0001 remains **Proposed** pending two answers from the platform team.

- **ADR-0001 O1** Does any program match `file too large: got <n> MB, limit <m> MB` exactly? If only people read it, the wording belongs in the code and the ADR can specify what the log must report.
- **ADR-0001 O2** Does `UPLOAD_MAX_MB=25` mean 25000000 bytes or 26214400 bytes? The draft uses 25000000 bytes.

The `int32` type sets the upper bound of `2147483647`. I’d document that bound and its type on a service limits page.

I’d record two separate decisions because each applies beyond uploads. Should I draft one ADR for reporting all invalid settings in one startup error and logging it at `error` before exit, and another for running integration tests against MinIO to exercise the S3 API?

The two planned CI tests belong in the implementation change. Once they exist, the test for `UPLOAD_MAX_MB=abc` can confirm ADR-0001 R1, and the test for HTTP 413 one byte over the limit can confirm the response in ADR-0001 R2.

The platform team approved the decision, and `@media-lead` owns it. What date should the record use for acceptance once the open points are resolved?

Should I add a reading guide? It would require every change under the paths it covers to end both its commit message and pull request description with `Implements` and `Defers` trailers when applicable.
