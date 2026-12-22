### File: docs/adr/0001-tool-for-password-management.md

````markdown
# Limit the size of files uploaded over HTTP

## Status

Proposed

## Context

The service stores files uploaded through `POST /files`. The platform team approved an upload-size limit, and
`@media-lead` owns the decision.

## Decision

We will limit uploaded files using a setting in megabytes and reject files that exceed the limit before storing them.

### Rules

#### Upload limit

- **R1** (`config`). When `UPLOAD_MAX_MB` is unset, the service uses an upload limit of 25 MB. When it is set,
  the service uses its value as the upload limit in MB.
- **R2** (`config`, `main`). When `UPLOAD_MAX_MB` is not a decimal integer or exceeds the supported range, the
  service exits before serving requests and logs the configuration error at `error` level.
- **R3** (`upload`). When a file submitted to `POST /files` exceeds the configured upload limit, the service
  returns HTTP 413 and does not store the file.
- **R4** (`upload`). When `POST /files` rejects a file for exceeding the upload limit, the service logs
  `file too large: got <n> MB, limit <m> MB` at `info` level, with `<n>` and `<m>` replaced by the file size and
  limit.

### Implementation notes

Adds no requirement. CI checks can submit a file one byte over the limit for R3 and start the service with
`UPLOAD_MAX_MB=abc` for R2. Use arithmetic wide enough to compare byte counts against large configured limits.

### Justification

A configurable limit lets deployments bound the size of stored uploads (R1, R3). Refusing invalid configuration
at startup makes a setting error visible before the service handles requests (R2). The rejection log gives operators
the file size and limit (R4).

### Alternatives considered

- **A1. Store the file before checking its size.** R3 excludes this approach because an oversized file would already
  be stored when the service rejects it.

## Consequences

Negative:

- Clients cannot upload files above the configured limit. The limit bounds the size of files the service stores (R3).

## Open points

- **O1.** Does MB mean 1000000 bytes or 1048576 bytes? The platform team decides; this affects R1 and R3.
- **O2.** Does a program match the exact rejection log text, or is it read only by people? The platform team
  decides; this affects whether R4 must retain the exact wording.
````

### Message to the user

The ADR remains Proposed until the platform team resolves the MB unit and whether software matches the log text.

Please add the `UPLOAD_MAX_MB` bound to a page of service limits: its `int32` representation sets the maximum at `2147483647`. Values above that bound stop startup.

I propose separate decisions for collecting all invalid settings into one error and for moving integration tests to a MinIO container. The first affects configuration validation across the service; the second changes the test infrastructure. Their reasons to change can differ from the upload limit.

Would you like a reading guide for the ADRs? It would commit changes under its mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
