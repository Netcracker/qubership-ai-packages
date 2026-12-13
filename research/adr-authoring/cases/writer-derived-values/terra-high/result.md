### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves the upload size limit.

## Context

The service stores files uploaded through `POST /files`. `internal/config` reads integer environment settings as
`int32` values.

## Decision

We will limit the size of uploaded files using a configurable limit and refuse uploads that exceed it.

### Terms

- **Upload size**: the number of bytes in the file submitted to `POST /files`.
- **Stops the start**: the service process exits before serving a request. The settings loader meets this outcome by
  returning an error.

### Rules

#### Configuration

- **R1** (`config`). The service reads the upload size limit in MB from `UPLOAD_MAX_MB`; when the setting is absent,
  the limit is 25 MB.
- **R2** (`config`, `main`). If `UPLOAD_MAX_MB` is not a base-10 integer or cannot be represented by the setting's
  integer type, the service stops the start.

#### Uploads

- **R3** (`upload`). When the upload size exceeds the configured limit, the upload handler responds with HTTP 413
  before the file body is stored.
- **R4** (`upload`). When the upload handler refuses a file because it exceeds the configured limit, it logs at
  `info` level using `file too large: got <n> MB, limit <m> MB`, with the upload size and limit in place of the
  placeholders.

### Implementation notes

Adds no requirement. Use arithmetic wide enough to compare the configured limit with the upload size without overflow.

### Justification

A configurable limit lets deployments bound upload size while retaining a common default (R1, R3). Stopping the start
on an invalid setting makes a configuration error visible before the service accepts traffic (R2). The refusal log
helps operators find the size and limit involved (R4).

### Alternatives considered

- **A1. Store the file and check its size afterward.** Rejected by R3: an oversized file would already have reached
  storage.

## Consequences

Negative:

- Clients uploading files above the configured limit receive HTTP 413 and must reduce the file size or use a deployment
  with a higher limit (R3).

## Open points

- **O1.** Does MB mean 1000000 bytes or 1048576 bytes? The platform team decides; this affects R1 and R3.
- **O2.** Are zero and negative values valid limits, or should they stop the start? The platform team decides; this
  affects R2 and R3.
- **O3.** Does a program, such as an alert or log query, match the exact text in R4? The platform team decides whether
  to retain the literal format or require only the severity, upload size, and limit.
````

### Message to the user

The platform team approved the decision, but the record remains Proposed until its open points are resolved. Which byte definition of MB should apply, should zero and negative limits be valid, and does a program match the exact refusal log text?

The proposed CI checks for a file one byte over the limit and for `UPLOAD_MAX_MB=abc` can be added to Confirmation when they exist.

The meeting notes also describe two decisions with broader scope: aggregate invalid settings into one startup error, and run integration tests against a MinIO container. Should those be recorded in separate ADRs?

Would you like a reading guide for the ADRs? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
