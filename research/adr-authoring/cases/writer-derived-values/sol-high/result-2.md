### File: docs/adr/0001-configurable-upload-size-limit.md

````markdown
# Enforce a configurable upload size limit on `POST /files`

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

The platform team approved the upload limit decision. O1 remains open.

## Context

`POST /files` receives files over HTTP and stores them in an object store. The service reads deployment settings from environment variables.

## Decision

We will enforce a configurable file size limit on `POST /files` and validate the limit at startup.

### Terms

- **Upload size** means the number of bytes in the file submitted to `POST /files`.
- **Megabyte (MB)** means 1000000 bytes.
- **Startup failure** means the service process exits before serving requests.

### Rules

#### Limit configuration

- **R1** (`config`). The `UPLOAD_MAX_MB` environment variable sets the upload limit in megabytes. When the variable is unset, the service uses 25 MB (25000000 bytes).
- **R2** (`config`, `startup`). If a set value of `UPLOAD_MAX_MB` cannot be parsed as a base-10 integer within the range of the setting's numeric type, the configuration loader returns an error that causes startup failure.

#### Upload rejection

- **R3** (`upload`). When an upload to `POST /files` exceeds the configured limit, the handler returns HTTP 413 and rejects the upload before writing any of the file to the object store.
- **R4** (`upload`). When `POST /files` rejects an upload for exceeding the configured limit, the handler logs `file too large: got <n> MB, limit <m> MB` at `info` level. `<n>` is the upload size and `<m>` is the configured limit, both in megabytes.

### Implementation notes

Adds no requirement. The configuration loader parses integer settings with `strconv.ParseInt(value, 10, 32)` and stores them as `int32` (R2). Use `int64` to convert the configured limit to bytes and compare it with the upload size (R3). The current maximum setting value of `2147483647` fits in `int32` in megabytes, and its byte equivalent fits in `int64`.

### Justification

A default gives deployments a limit without configuration, and startup validation makes typos and out-of-range overrides visible when the service starts (R1, R2). Rejecting oversized files before storage avoids object writes for rejected uploads and gives clients a status code they can act on (R3). Logging both sizes lets operators diagnose a rejection from the log entry (R4).

### Alternatives considered

- **A1. Use the default when parsing `UPLOAD_MAX_MB` fails.** R2 rules this out because a deployment could start with a limit its operator did not intend.
- **A2. Store the file and delete it if it exceeds the limit.** R3 rules this out because the upload would already have consumed object-store capacity.

## Consequences

**Positive**

- Operators can adjust the limit for an individual deployment without rebuilding the service (R1).

**Negative**

- A bad `UPLOAD_MAX_MB` value can leave a deployment unavailable until an operator corrects or unsets the variable (R2).
- Repeated oversized uploads increase log volume (R4).

## Open points

- **O1.** Does an alert, log query, or other consumer depend on the exact text in R4? The platform team will confirm whether the wording is part of the contract or whether the contract covers the log level and the two values.
````

### Message to the user

ADR-0001 records the upload limit. It stays `Proposed` pending one question for the platform team. Does an alert, log query, or other consumer depend on the exact rejection message, or can the wording change as long as the `info` log reports both sizes? The draft uses decimal megabytes (1000000 bytes each).

The planned CI checks are an upload one byte over the limit that returns HTTP 413 (ADR-0001 R3) and a service start with `UPLOAD_MAX_MB=abc` that exits before serving requests (ADR-0001 R2).

- Would you like a separate ADR for collecting every invalid setting in one error from `loadSettings` and having `main` log the error at `error` level before exiting?
- Would you like a separate ADR for moving `test/integration` from the in-memory fake to a MinIO container so the suite exercises an S3 API?
- Do you want an ADR reading guide that requires `Implements` and `Defers` trailers, as applicable, in commit messages and pull request descriptions for changes to the code it covers?
