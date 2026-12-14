### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves the upload size limit decision.

## Context

`internal/upload` handles `POST /files`. The service stores files supplied in HTTP uploads.

`internal/config` parses integer settings as signed 32-bit integers. The repository has no page that documents the
resulting bounds.

## Decision

We will limit the size of files uploaded through `POST /files` using a configurable limit in megabytes.

### Terms

- **Upload size**: the number of bytes in the file supplied in a `POST /files` request.
- **Stops the start**: the service process exits before serving a request. Configuration loading meets this outcome
  by returning an error to the entry point.

### Rules

#### Configuration

- **R1** (`config`). The `UPLOAD_MAX_MB` environment variable sets the upload size limit in megabytes. When the
  variable is absent, the limit is 25 MB.
- **R2** (`config`, `main`). If `UPLOAD_MAX_MB` is not a valid integer or exceeds the supported integer bound,
  the service stops the start.

#### Uploads

- **R3** (`upload`). When an upload size exceeds the configured limit, the upload handler returns HTTP 413 and does
  not store the file body.
- **R4** (`upload`). When the upload handler refuses an upload under R3, it logs at `info` level using
  `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size and `<m>` is the configured limit.

### Implementation notes

Adds no requirement. Compare sizes in a type wide enough to represent the configured limit after conversion to bytes.

### Justification

A configurable limit lets operators bound the size of stored uploads (R1, R3). Refusing invalid configuration
prevents the service from starting with an unintended limit (R2). The refusal log gives operators the observed size
and the configured limit (R4).

### Alternatives considered

- **A1. Store an oversized upload and reject it afterward.** Rejected by R3: the file body would already have been
  stored.

## Consequences

Negative:

- Clients uploading files over the configured limit receive HTTP 413 (R3).

## Open points

- **O1.** Does one MB mean 1000000 bytes or 1048576 bytes? The platform team decides; this affects R1, R3, and R4.
- **O2.** Are zero and negative values of `UPLOAD_MAX_MB` valid, or should they stop the start? The platform team
  decides; this affects R2 and R3.
- **O3.** Does a program match the exact refusal log text, or is its wording free to change as long as it identifies
  the upload size and limit? The platform team decides; this affects R4.
````

### Message to the user

The record remains proposed until the open points are resolved. The meeting notes approve the decision but do not give an acceptance date.

Please add a page of limits documenting the signed 32-bit bounds for integer settings, including the maximum `UPLOAD_MAX_MB` value of 2147483647. Then cite that page from the configuration rule.

Should the repository adopt an ADR reading guide? It would commit changes to mapped code paths to ending both commit messages and pull request descriptions with `Implements` and `Defers` trailers.

I propose separate decisions for collecting all invalid settings in one startup error and for moving integration tests to a MinIO container. Both reach beyond the upload size limit and can change independently. The requested CI checks for an upload one byte over the limit and for `UPLOAD_MAX_MB=abc` can confirm R3 and R2 when they land.
