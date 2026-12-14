### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves the decision.

## Context

The service accepts file uploads through `POST /files`. Uploads use object storage. The service reads its settings from
environment variables.

## Decision

We will limit the size of uploaded files through a configurable maximum and refuse uploads that exceed it.

### Terms

- **Upload size**: the number of bytes in the body of a `POST /files` request.
- **MB**: `<bytes per MB>` bytes.

### Rules

#### Configuration

- **R1** (`config`). When `UPLOAD_MAX_MB` is absent, the service uses a limit of 25 MB.
- **R2** (`config`, `main`). When `UPLOAD_MAX_MB` is not an integer or exceeds its supported range, the service logs
  an error and exits before serving requests.

#### Uploads

- **R3** (`upload`). When the upload size exceeds the limit set by `UPLOAD_MAX_MB`, the service returns HTTP 413
  without storing the body.
- **R4** (`upload`). When the service refuses an upload under R3, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level, with `<n>` representing the upload size and `<m>`
  representing the limit.

### Implementation notes

Adds no requirement. CI can exercise R3 with a body one byte over the configured limit and R2 by starting the service
with `UPLOAD_MAX_MB=abc`.

### Justification

A configurable limit lets operators bound upload sizes, and a default supplies a limit without requiring a setting
(R1, R3). Reporting invalid configuration at startup makes the setting error visible to operators (R2). The refusal
log provides the upload size and limit for investigation (R4).

### Alternatives considered

- **A1. Store an upload before checking its size.** Rejected by R3: an oversized body would reach object storage.

## Consequences

Negative:

- Clients uploading bodies over the configured limit receive HTTP 413 and must reduce the upload size or use a higher
  configured limit (R3).

## Open points

- **O1.** Does MB mean 1000000 bytes or 1048576 bytes? The platform team decides; this affects R1, R3, and R4.
- **O2.** Is the exact refusal log text matched by a program, or can its wording change? The platform team decides;
  this affects R4.
- **O3.** How is the upload size represented in MB in the refusal log when it is not a whole number of MB? The
  platform team decides; this affects R4.
````

### Message to the user

The record remains proposed while the open points are unresolved.

The current `int32` representation limits `UPLOAD_MAX_MB` to 2147483647. Add that bound to a page of service limits; the ADR refers to the supported range without making the representation part of the decision.

The meeting also settled two decisions with broader scope: collecting all invalid settings into one startup error, and using a MinIO container for integration tests. I propose separate ADRs for those decisions, including the error-level startup log and the move from the in-memory fake.

Would you like an ADR reading guide? It would commit changes to code under the paths it maps to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
