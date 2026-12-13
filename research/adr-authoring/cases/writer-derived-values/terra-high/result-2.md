### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves the upload-size decision.

## Context

`example/media-store` stores files uploaded over HTTP. The `POST /files` endpoint is handled by `internal/upload`.
Configuration is read from environment variables by `internal/config`.

## Decision

We will limit the size of files uploaded through `POST /files`, with a configurable limit and a diagnostic when an
upload exceeds it.

### Terms

- **Stops the start**: the service process exits before serving a request. Configuration loading meets this outcome
  by returning an error to the entry point.

### Rules

#### Configuration

- **R1** (`internal/config`). The service reads the upload-size limit in megabytes from `UPLOAD_MAX_MB` and uses
  25 MB when the setting is absent.
- **R2** (`internal/config`, `main`). If `UPLOAD_MAX_MB` is not a base-10 integer or cannot be represented by the
  setting's integer type, the service stops the start.

#### Uploads

- **R3** (`internal/upload`). When a file in a `POST /files` request is larger than the configured upload-size
  limit, the service returns HTTP 413 without storing the body.
- **R4** (`internal/upload`). When the service refuses a `POST /files` upload for exceeding the configured limit, it
  logs `file too large: got <n> MB, limit <m> MB` at info level, with the upload size and limit in place of
  `<n>` and `<m>`.

### Implementation notes

Adds no requirement. `internal/config` parses integer settings with `strconv.ParseInt(value, 10, 32)` and stores them
as `int32`. Conversion from the configured limit to bytes needs enough range to avoid overflow.

### Justification

A configurable limit lets operators bound upload size while retaining a default for installations that do not set
one (R1). Rejecting an invalid setting prevents the service from starting with an unintended limit (R2). The HTTP
response and diagnostic make an oversized upload identifiable to clients and operators (R3, R4).

### Alternatives considered

- **A1. Store an oversized upload and reject it afterward.** Rejected by R3: the upload body would already have
  reached storage.
- **A2. Start with the default when `UPLOAD_MAX_MB` cannot be parsed.** Rejected by R2: an operator's invalid
  configuration would go unnoticed at startup.

## Consequences

Negative:

- Clients uploading files above the configured limit receive HTTP 413 (R3).
- An invalid `UPLOAD_MAX_MB` prevents the service from starting until the configuration is corrected (R2).

## Open points

- **O1.** Does MB mean 1000000 bytes or 1048576 bytes? The platform team decides. This affects R1, R3, and R4.
- **O2.** Are zero and negative values of `UPLOAD_MAX_MB` valid, or should they stop the start? The platform team
  decides. This affects R1 and R2.
- **O3.** Does a log query or alert match the exact text in R4, or is the text illustrative? If it is illustrative,
  which precision or rounding should report the upload size in MB? The platform team decides. This affects R4.
- **O4.** Does “without storing the body” in R3 prohibit any write to object storage, or must it only leave no
  stored object after refusal? The platform team decides. This affects R3.
````

### Message to the user

The ADR is proposed because the upload limit has open points. The platform team approved the decision, but the notes do not give an acceptance date or settle those points.

The notes also describe two decisions that can change independently of the upload limit: collecting all invalid settings into one startup error, and moving integration tests from the in-memory fake to a MinIO container. Should each have its own ADR?

The requested CI checks belong in the upload ADR’s confirmation section once they exist: an upload one byte over the limit returning 413, and startup with `UPLOAD_MAX_MB=abc` stopping.

Should the repository adopt an ADR reading guide? It would require changes to code under the mapped paths to end their commit messages and pull request descriptions with `Implements` and `Defers` trailers.
