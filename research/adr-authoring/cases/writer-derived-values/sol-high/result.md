### File: docs/adr/0001-enforce-upload-size-limit.md

````markdown
# Enforce a configurable upload size limit and validate settings at startup

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- The platform team approved the upload limit and startup validation.

## Context

`internal/upload` handles `POST /files` and stores files in an object store. Uploads consume storage capacity, and deployments can have different capacity available. `internal/config` reads settings from environment variables at startup.

## Decision

We will enforce a configurable size limit on `POST /files` before storing an upload. We will validate the limit with the other startup settings and report all invalid settings in one error.

### Terms

- The **upload size** is the number of bytes in the file submitted to `POST /files`.
- A **megabyte (MB)** is 1000000 bytes.
- The service **stops the start** when its process exits before serving any HTTP request.

### Rules

#### Startup configuration

- **R1** (`config`). The configuration loader reads `UPLOAD_MAX_MB` as the upload limit in whole megabytes and defaults to 25 MB (25000000 bytes) when the variable is unset. A value that fails to parse as a base-10 integer representable by the setting’s type is invalid.
- **R2** (`config`). If any environment settings read at startup are invalid, the configuration loader returns one error that identifies every invalid setting by its environment variable name.
- **R3** (`startup`). When the configuration loader returns an error for invalid settings, `main` logs the error at `error` level and stops the start.

#### Upload handling

- **R4** (`upload`). When the upload size for `POST /files` exceeds the upload limit, the handler returns HTTP 413 and skips writing the request body to the object store. A file at or below the limit passes the size check.
- **R5** (`upload`). When the handler rejects a `POST /files` upload for exceeding the upload limit, it logs `file too large: got <n> MB, limit <m> MB` at `info` level. `<n>` is the upload size in MB, and `<m>` is the upload limit in MB.

### Implementation notes

Adds no requirement. For R1, reuse the existing integer parsing in `loadSettings`. It uses `strconv.ParseInt(value, 10, 32)` and stores the result as an `int32`, whose largest value is `2147483647`. For R4, convert the configured limit to bytes with `int64` arithmetic before comparing sizes.

### Justification

A setting lets operators choose a limit that fits their deployment (R1). Reporting every invalid setting together lets operators correct multiple values in one deployment attempt (R2, R3).

Rejecting an oversized upload before storage avoids object-store writes and cleanup (R4). The rejection log gives operators both sizes so they can see how far the upload exceeded the limit (R5).

### Alternatives considered

- **A1. Store the request body before checking its size.** R4 rules this out because oversized uploads would consume object-store capacity before rejection.
- **A2. Return the first invalid setting.** R2 rules this out because operators could need several startup attempts to discover all invalid settings.

## Consequences

### Negative

- A deployment with invalid settings needs a configuration correction and another launch before the affected instances can serve requests (R3).

## Open points

- **O1.** The platform team needs to determine whether an alert, log query, or other consumer matches the exact text in R5. A consumer that matches the text makes the wording part of the contract. Otherwise, R5 can require the log level and both sizes while leaving the wording to the implementation.
````

### Message to the user

ADR-0001 records the platform team’s approval and remains Proposed while the log contract is open. Does an alert, log query, or other consumer match the exact `file too large: got <n> MB, limit <m> MB` text?

The planned CI checks are an upload one byte over the limit that returns HTTP 413 and a service launch with `UPLOAD_MAX_MB=abc` that exits before serving requests.

Should a separate ADR record the move from the in-memory fake to a MinIO container so the integration suite exercises an S3 API?

Do you want an ADR reading guide that commits changes under its mapped paths to using `Implements` and `Defers` trailers, as applicable, at the end of commit messages and pull request descriptions?
