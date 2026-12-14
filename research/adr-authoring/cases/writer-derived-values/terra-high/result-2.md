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

`internal/upload` handles `POST /files` for files stored in an object store. Operators configure the service through
environment variables.

## Decision

We will limit the size of files uploaded through `POST /files`, with an operator-configurable limit and a default.

### Terms

- **Stops the start**: the service process exits before serving a request. The settings loader contributes to this
  outcome by returning an error.

### Rules

#### Upload limit

- **R1** (`upload`). When a file uploaded through `POST /files` exceeds the configured upload size limit, the handler
  returns HTTP 413 and does not store the file body.
- **R2** (`config`). The service reads the upload size limit in megabytes from `UPLOAD_MAX_MB`. When the variable is
  unset, the service uses 25 MB.
- **R3** (`config`, `main`). When `UPLOAD_MAX_MB` is not a valid integer or exceeds the value supported by the setting,
  the service stops the start.
- **R4** (`upload`). When the handler refuses a file uploaded through `POST /files` because it exceeds the configured
  limit, the service logs `file too large: got <n> MB, limit <m> MB` at info level, with the file size and limit
  substituted for `<n>` and `<m>`.

### Implementation notes

Adds no requirement. A CI test can upload a file one byte over the configured limit and check for HTTP 413 and the
absence of the stored body (R1). A service startup test can set `UPLOAD_MAX_MB=abc` and check that the process exits
before serving requests (R3).

### Justification

A configurable limit lets operators bound the size of individual uploads while retaining a default for installations
that do not set one (R1, R2). Stopping the start on an invalid setting prevents the service from running with an
unintended limit (R3). The refusal log gives operators the file size and configured limit (R4).

### Alternatives considered

- **A1. Store the entire file before checking its size.** Rejected by R1: the service would store a body that exceeds
  the configured limit.
- **A2. Use a fixed upload limit.** Rejected by R2: operators could not configure the limit for their deployment.

## Consequences

Negative:

- Clients uploading files above the configured limit receive HTTP 413 (R1).
- An invalid `UPLOAD_MAX_MB` prevents the service from starting (R3).

## Open points

- **O1.** Does one MB mean 1000000 bytes or 1048576 bytes? The platform team decides; the answer affects R1 and R2.
- **O2.** Does a program match the exact text of the refusal log, or is the text intended only for people? The
  platform team decides; the answer affects R4.
- **O3.** Which values at or below zero are valid for `UPLOAD_MAX_MB`, and what do they mean? The platform team
  decides; the answer affects R2 and R3.
````

### Message to the user

The record remains Proposed because the meaning of MB, the behavior of nonpositive limits, and whether software matches the refusal log are unsettled.

Should the MB unit be 1000000 or 1048576 bytes? Should zero or negative limits be valid, and if so, what should they mean? Does any program match the exact refusal log text?

The `int32` upper bound follows from the existing settings representation. Add the supported range of `UPLOAD_MAX_MB` to a page of service limits so operators can find it.

The decisions to aggregate errors for all settings and to run integration tests against a MinIO container have broader scope than the upload limit. Should each be recorded in a separate ADR?

Should the repository add an ADR reading guide? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
