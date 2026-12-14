### File: docs/adr/0001-enforce-upload-size-limit.md

````markdown
# Enforce a configurable upload size limit before storage

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- The platform team approved the upload size limit and startup validation.

## Context

The service receives file uploads through `POST /files` and writes them to an object store. It reads integer settings from environment variables. The settings loader calls Go's `strconv.ParseInt` with base 10 and a bit size of 32. The parser reports syntax errors for malformed integers and range errors for integers outside the requested signed range. [Go documentation for `strconv.ParseInt`](https://pkg.go.dev/strconv#ParseInt)

## Decision

We will enforce a configurable upload size limit before storage. At startup, we will validate the upload limit with the other settings and report configuration errors together.

### Terms

- **Upload size** is the number of bytes in the file submitted to `POST /files`.
- **Megabyte (MB)** means 1000000 bytes.

### Rules

#### Startup configuration

- **R1** (`internal/config`). The settings loader reads `UPLOAD_MAX_MB` as a base-10 integer in megabytes. When the variable is unset, the loader uses 25 MB (25000000 bytes). A value that fails integer syntax or range validation is invalid.
- **R2** (`internal/config`). When any startup environment setting is invalid, the settings loader returns one error that identifies every invalid startup setting and the reason each value failed validation.
- **R3** (`main`). When the settings loader returns an error, `main` logs it at `error` level and exits before the service handles any requests.

#### Upload handling

- **R4** (`internal/upload`). When the upload size exceeds the configured limit, the `POST /files` handler returns HTTP `413` without writing the upload body to the object store. Uploads at or below the limit pass the size check.
- **R5** (`internal/upload`). When the `POST /files` handler rejects an upload under R4, it logs `file too large: got <n> MB, limit <m> MB` at `info` level. `<n>` is the upload size in MB and `<m>` is the configured limit in MB.

### Implementation notes

Adds no requirement. Convert the configured limit to `int64` before multiplying by the number of bytes per megabyte so the conversion for R4 can represent the full range of the setting.

### Justification

Operators can tune the upload limit for each deployment. A default covers deployments that leave the variable unset (R1). Validating settings before serving traffic prevents an instance from serving with an unintended limit. Reporting all invalid settings together lets operators correct them in one pass (R2, R3).

Checking the limit before storage keeps oversized files out of the object store. HTTP `413` lets clients identify the reason for refusal, and the rejection log gives operators the two values they need to investigate (R4, R5).

### Alternatives considered

- **A1. Use a fixed upload limit.** R1 rules this out because operators need to set the limit per deployment.
- **A2. Use the default when an explicit limit is invalid.** R1 through R3 rule this out because the service could start with a limit the operator did not intend.
- **A3. Return the first invalid startup setting.** R2 rules this out because operators would have to retry startup to discover additional invalid settings.

## Consequences

### Negative

- A deployment that lowers the limit can reject files that clients uploaded successfully under its previous limit (R4).

## Open points

- **O1.** Does a dashboard, alert, or other program match the exact rejection log text in R5? The platform team decides whether R5 preserves the literal text or guarantees only the level, the rejection reason, the upload size, and the configured limit.
````

### Message to the user

ADR-0001 is proposed pending one logging question. Does any dashboard, alert, or other program match `file too large: got <n> MB, limit <m> MB` verbatim, or can the wording vary as long as the `info` log identifies the rejection and reports both sizes in MB? What date did the platform team approve the decision?

The CI checks should cover a file one byte over the configured limit returning HTTP `413` and a service started with `UPLOAD_MAX_MB=abc` exiting before it serves requests. I suggest documenting the current `int32` maximum of `2147483647` for `UPLOAD_MAX_MB` on a service limits page.

Would you like a separate ADR for moving `test/integration` from the in-memory fake to a MinIO container so the suite exercises an S3 API over HTTP?

Would you like an ADR reading guide and corresponding agent instructions? That would commit the team to adding `Implements` and `Defers` trailers, as applicable, to commit messages and pull request descriptions for changes under the paths the guide maps.
