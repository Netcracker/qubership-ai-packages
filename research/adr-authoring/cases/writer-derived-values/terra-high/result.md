### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

## Context

`internal/upload` handles `POST /files`. The service stores uploaded files in an object store.

## Decision

We will limit upload size through an environment setting and refuse uploads that exceed the limit before storing them.

### Terms

- **Upload size**: the size in bytes of the file supplied in a `POST /files` request.

### Rules

#### Upload limit

- **R1** (`internal/config`). `UPLOAD_MAX_MB` sets the upload size limit in megabytes. When the setting is absent, the
  limit is 25 MB.
- **R2** (`internal/config`, `main`). When `UPLOAD_MAX_MB` is not a valid integer or exceeds its supported range, the
  service stops before serving requests.
- **R3** (`internal/upload`). When an upload exceeds the configured limit, the service returns HTTP 413 and does not
  store the upload body.
- **R4** (`internal/upload`). When the service refuses an upload because it exceeds the limit, it logs at `info` level
  using `file too large: got <n> MB, limit <m> MB`, with the upload size and limit in place of the placeholders.

## Open points

- **O1.** Should one MB mean 1000000 bytes or 1048576 bytes? The platform team decides; this affects R1 and R3.
- **O2.** Should zero and negative values of `UPLOAD_MAX_MB` be accepted or stop the service? The platform team decides;
  this affects R2.
- **O3.** Does a program match the exact text of the oversized-upload log, or is the text for people only? The platform
  team decides; if it is for people only, R4 should specify the information and severity without fixing the wording.
- **O4.** For a request whose size is not known before its body is read, does “before the body is stored” forbid
  temporary storage as well as a completed object? The platform team decides; this affects R3.
````

### Message to the user

The platform team’s approval is recorded in the meeting notes, but ADR-0001 remains proposed until the open points are resolved. No acceptance date was supplied.

The requested CI checks belong in the record’s Confirmation section once they exist: an upload one byte over the limit returning 413, and startup with `UPLOAD_MAX_MB=abc` stopping the service.

Please add the `int32` upper bound for `UPLOAD_MAX_MB`, 2147483647, to a limits page. The bound follows from the setting’s type rather than a separate choice.

I propose separate decisions for collecting all invalid settings in one startup error and for moving integration tests from the fake object store to MinIO. Those choices can change independently of the upload limit.

Should the repository add an ADR reading guide? It would commit changes under the paths it maps to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
