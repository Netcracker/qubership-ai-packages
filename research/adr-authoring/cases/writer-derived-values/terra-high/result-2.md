### File: docs/adr/0001-limit-http-upload-size.md

````markdown
# Limit the size of HTTP file uploads

## Status

Proposed

## Context

The service accepts file uploads through `POST /files`.

## Decision

We will limit the size of HTTP file uploads using an environment setting and reject uploads that exceed it before storing their bodies.

### Terms

- **Upload size**: the number of bytes in the file supplied to `POST /files`.
- **Stops the start**: the service process exits before serving a request. A settings loader stops the start by returning an error to the entry point.

### Rules

#### Upload limit

- **R1** (`config`). `UPLOAD_MAX_MB` sets the upload limit in megabytes. When the setting is absent, the limit is 25 MB.
- **R2** (`upload`). When a file's upload size exceeds the configured limit, `POST /files` returns HTTP 413 and does not store the file body.
- **R3** (`upload`). When `POST /files` rejects a file for exceeding the configured limit, the service logs its upload size and the configured limit at `info` level using `file too large: got <n> MB, limit <m> MB`.

#### Invalid configuration

- **R4** (`config`, `main`). When `UPLOAD_MAX_MB` is not a base-10 integer or cannot be represented by its storage type, the service stops the start.

### Implementation notes

Adds no requirement. Convert the configured limit to bytes using arithmetic wide enough to hold the result before comparing it with an upload size (R1, R2).

## Open points

- **O1.** Does one megabyte mean 1000000 bytes or 1048576 bytes? The platform team decides; the answer affects R1 and R2.
- **O2.** Does a program match the exact text of the oversized-upload log message, or is the text for human readers only? The platform team decides; the answer affects R3.
- **O3.** How should the service determine and report the upload size in R3 when it stops reading an oversized request before receiving the complete file? The platform team decides whether to read the remainder or report a different size.
````

### Message to the user

The record is proposed because the meeting notes leave the megabyte definition and the logging questions in its open points. The platform team’s approval does not resolve those details.

Should the repository add a page of limits documenting the `int32` bound for `UPLOAD_MAX_MB`, including its maximum of 2147483647? The bound follows from the existing storage type, so the ADR refers to that type’s representable range rather than treating the number as a separate decision.

Should the configuration error aggregation and the move from the in-memory object-store fake to a MinIO container each have a separate ADR? They apply beyond upload-size enforcement and can change for different reasons. The proposed CI tests for an upload one byte over the limit and for `UPLOAD_MAX_MB=abc` can confirm the upload ADR’s rules once those tests exist.

Should the repository add an ADR reading guide? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

Were any alternatives to the upload limit considered? The notes do not identify one, so the record does not invent an alternative or a reason for rejecting it.
