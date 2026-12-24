### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploads to `POST /files` before storing the request body

## Status

Proposed

## Context

`internal/upload` handles `POST /files`. The service reads integer settings from environment variables.
`internal/config` uses [`strconv.ParseInt`](https://pkg.go.dev/strconv#ParseInt) with base 10 and a bit size of 32.
The parser returns an error for invalid syntax or a value outside the signed 32-bit range.

## Decision

We will set the upload limit through `UPLOAD_MAX_MB` and stop the service at startup if the setting is invalid.
We will reject uploads that exceed the limit before storing their bodies.

### Terms

- **Upload size**: the number of bytes in the request body of a `POST /files` request.
- **Upload limit**: the maximum upload size in bytes. R1 defines how to calculate it.
- **Stop at startup**: the service process exits before serving any request. The configuration parser meets this
  requirement by returning an error to the entry point.

### Rules

#### Upload limit

- **R1** (`internal/config`). `UPLOAD_MAX_MB` sets the upload limit in megabytes (MB). The default is 25 MB
  (25000000 bytes) when the variable is unset. Each MB equals 1000000 bytes.
- **R2** (`internal/config`, `main`). If `UPLOAD_MAX_MB` is set and its value is invalid as a base-10 integer or
  falls outside the supported range for the setting, the service stops at startup.
- **R3** (`main`). When an invalid `UPLOAD_MAX_MB` stops the service at startup, the entry point logs the
  configuration error at `error` level before exiting. The error identifies `UPLOAD_MAX_MB` and the reason
  the value is invalid.

#### Upload rejection

- **R4** (`internal/upload`). When the upload size exceeds the upload limit, the handler returns HTTP 413
  and stores no part of the request body.
- **R5** (`internal/upload`). When the handler rejects an upload for exceeding the upload limit, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level. The log entry reports the upload size as `<n>`
  and the upload limit as `<m>`.

### Implementation notes

Adds no requirement. For R1, convert the configured value to `int64` before multiplying by the number of bytes
per MB. For R4, compare byte counts so that rounding to whole megabytes can't hide an excess of one byte.

### Justification

Stopping at startup prevents the service from accepting uploads under an unintended limit after a configuration
error (R2). Checking the size before storage keeps rejected uploads out of the object store (R4).

## Open points

- **O1.** Should `@media-lead` and the platform team confirm that one MB means 1000000 bytes as proposed,
  or does `UPLOAD_MAX_MB` use 1048576 bytes per unit? The choice affects R1, R4, and R5.
- **O2.** Does any program match the exact log text in R5? `@media-lead` and the platform team must decide
  whether to keep the literal format as an interface or require only the log level, the reason for rejection,
  the upload size, and the upload limit.
````

### Message to the user

The platform team approved the decision, and `@media-lead` owns it. ADR-0001 remains **Proposed** pending two answers.

- Does `UPLOAD_MAX_MB` count 1000000 or 1048576 bytes per unit? I used 1000000. The choice determines the file size for the CI test that expects HTTP 413 one byte over the limit.
- Does any program match `file too large: got <n> MB, limit <m> MB`? I kept the exact text pending confirmation. If only people read it, the wording belongs in code and the ADR can specify what the log reports.

I left the numeric maximum out of the ADR because it follows from the `int32` representation. I propose documenting `2147483647` as the maximum for `UPLOAD_MAX_MB` on a service limits page.

The two CI cases belong in **Confirmation** once the tests exist. The second starts the service with `UPLOAD_MAX_MB=abc` and checks that it exits before serving requests.

I propose separate ADRs for reporting all invalid settings in one startup error at `error` level and for replacing the in-memory fake with a MinIO container in `test/integration`. Those choices govern all settings and the integration suite, respectively. Should I draft both?

Should I add a reading guide under `docs/adr/`? It would require every change to the code it covers to end both the commit message and the pull request description with the applicable `Implements` and `Defers` trailers.
