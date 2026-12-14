### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves the upload size decision.

## Context

`internal/upload` handles `POST /files`. The service stores files that users upload over HTTP.

`internal/config` parses integer settings with `strconv.ParseInt(value, 10, 32)` and stores them as `int32` values.

## Decision

We will limit the size of files uploaded through `POST /files`, with a limit set by an environment variable.

### Terms

- **Stops the start**: the service process exits before serving a request. Configuration loading meets this outcome by returning an error to the entry point.

### Rules

#### Upload limit

- **R1** (`config`). When `UPLOAD_MAX_MB` is unset, the upload limit is 25 MB.
- **R2** (`upload`). When a file uploaded through `POST /files` exceeds the limit set by `UPLOAD_MAX_MB`, the service returns HTTP 413 and does not store the file body.
- **R3** (`upload`). When the service rejects a file under R2, it logs `file too large: got <n> MB, limit <m> MB` at `info` level, with the file size and limit substituted for the placeholders.

#### Invalid configuration

- **R4** (`config`, `main`). When `UPLOAD_MAX_MB` is not a number or is too large for its stored integer type, the service stops the start.

### Justification

A configurable limit lets operators bound the size of individual uploads (R1, R2). The log gives operators the size and limit involved in a rejection (R3). Stopping the start prevents the service from running with an invalid upload limit (R4).

### Alternatives considered

- **A1. Store an oversized file and reject it afterward.** Rejected by R2: the object store would receive the file body despite the limit.
- **A2. Ignore an invalid `UPLOAD_MAX_MB` value and use the default.** Rejected by R4: the service would run with a limit different from the configured value.

## Consequences

Negative:

- Clients that send a file over the configured limit receive HTTP 413 and must reduce the file size or use a service with a higher limit (R2).

## Open points

- **O1.** Does MB mean 1000000 bytes or 1048576 bytes? The platform team decides; the answer affects R1 and R2.
- **O2.** Does a program match the exact text of the rejection log, or is the text intended for people? The platform team decides; the answer affects R3.
- **O3.** Which values of `UPLOAD_MAX_MB` at or below zero are valid, and what happens for invalid values? The platform team decides; the answer affects R1, R2, and R4.
````

### Message to the user

The record remains proposed until the open points are resolved. Which MB definition, log-text contract, and behavior for zero or negative limits should the platform team choose?

The `int32` maximum is a consequence of the existing representation. Add the bound of `UPLOAD_MAX_MB`, 2147483647, to a page of service limits.

The notes also describe two decisions that can change independently of the upload limit: collecting all invalid settings into one startup error, and using a MinIO container for integration tests. Should those be recorded in separate ADRs?

The planned CI checks for an upload one byte over the limit and for `UPLOAD_MAX_MB=abc` can be added to the record’s Confirmation section when they exist.

Should the repository add an ADR reading guide? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
