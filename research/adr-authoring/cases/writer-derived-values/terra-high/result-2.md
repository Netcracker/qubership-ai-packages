### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

## Context

The service accepts file uploads through `POST /files`. `internal/config` reads integer settings from environment
variables and stores them as `int32` values.

## Decision

We will limit the size of files uploaded through `POST /files` using a configurable limit.

### Rules

#### Upload limit

- **R1** (`internal/config`). When `UPLOAD_MAX_MB` is unset, the service uses a limit of 25 MB.
- **R2** (`internal/config`, `main`). When `UPLOAD_MAX_MB` is not a base-10 integer or is outside the range of an
  `int32`, the service exits before serving requests.
- **R3** (`internal/upload`). When a file uploaded through `POST /files` exceeds the configured limit, the service
  returns HTTP 413 without storing the body in the object store.
- **R4** (`internal/upload`). When the service refuses an upload for exceeding the limit, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level, with `<n>` replaced by the file size and `<m>` by the
  configured limit.

### Implementation notes

Adds no requirement. The CI test described in the meeting can exercise R3 with a file one byte over the limit. A
service startup test using `UPLOAD_MAX_MB=abc` can exercise one case of R2.

### Justification

A configurable limit lets operators choose the maximum upload size, while the default applies when they leave the
setting unset (R1). Rejecting invalid settings at startup prevents the service from running with an unintended limit
(R2). The response and log make an oversized upload visible to the client and operator (R3, R4).

### Alternatives considered

The meeting notes do not record any alternatives.

## Consequences

Negative:

- Clients uploading a file over the configured limit receive HTTP 413 and must reduce the file size or use a service
  configured with a larger limit (R3).

## Open points

- **O1.** Does one MB mean 1000000 bytes or 1048576 bytes? `@media-lead` decides; this affects R1, R3, and R4.
- **O2.** Does a program match the exact log text, or is the message read only by people? `@media-lead` decides;
  this affects whether R4 must preserve the wording and format.
- **O3.** Are zero and negative `UPLOAD_MAX_MB` values valid, and if so, what upload limit does each represent?
  `@media-lead` decides; this affects R2 and R3.
````

### Message to the user

The platform team approved the decision, but the record remains Proposed until the open points are resolved.

Should the repository add an ADR reading guide? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

I propose separate decisions for collecting all invalid settings into one startup error and for moving integration tests to a MinIO container. Those choices have broader scopes than the upload limit. The startup test with `UPLOAD_MAX_MB=abc` can confirm one case of R2.

I also propose a page of limits documenting the `int32` bound on `UPLOAD_MAX_MB`: 2147483647 is the maximum value. The ADR leaves that implementation-derived bound out of its rules.

If no program matches the upload log text, I recommend retaining its severity and diagnostic information while leaving its exact wording to the implementation.
