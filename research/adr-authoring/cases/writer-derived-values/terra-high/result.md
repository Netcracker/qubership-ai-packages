### File: docs/adr/0001-limit-http-upload-size.md

````markdown
# Limit the size of HTTP uploads

## Status

Proposed

## Context

The service accepts file uploads through `POST /files` and stores them in an object store.

## Decision

We will limit upload size with a setting expressed in megabytes and refuse uploads that exceed the limit.

### Terms

- **Upload size**: the number of bytes in the file supplied in a `POST /files` request.
- **Stops startup**: the process exits before serving a request. The settings loader meets this outcome by returning an
  error to the entry point.

### Rules

#### Upload limit

- **R1** (`config`). The service reads the upload limit in megabytes from `UPLOAD_MAX_MB`. When the setting is unset,
  the limit is 25 MB.
- **R2** (`upload`). When an upload size exceeds `UPLOAD_MAX_MB` multiplied by `<bytes per MB>`, the upload handler
  returns HTTP 413 and does not store the file body.
- **R3** (`upload`). When the upload handler refuses an upload under R2, it logs at `info` level using
  `file too large: got <n> MB, limit <m> MB`, with the upload size and configured limit in place of the placeholders.

#### Invalid configuration

- **R4** (`config`, `entry point`). When `UPLOAD_MAX_MB` is not a base-10 integer or is outside the range of its
  `int32` setting, the service stops startup.

### Implementation notes

Adds no requirement. Compare byte counts without overflowing when converting the configured limit to bytes. A
streaming check can enforce R2 when the request does not declare its length.

## Open points

- **O1.** Should one MB mean 1000000 bytes or 1048576 bytes? The platform team decides; the answer affects R2.
- **O2.** Should zero and negative values of `UPLOAD_MAX_MB` be accepted as limits or rejected at startup? The platform
  team decides; the answer affects R1, R2, and R4.
- **O3.** Does a program match the exact text of the upload refusal log, or can its wording change? The platform team
  decides; the answer affects R3.
- **O4.** How should the upload size in the refusal log be represented when it is not a whole number of megabytes:
  rounded, truncated, or expressed as a fraction? The platform team decides; the answer affects R3.
````

### Message to the user

The platform team’s approval is recorded in the meeting notes, but the ADR remains Proposed until the open points are resolved.

The exact refusal log text is retained pending clarification on whether another program matches it. If no program depends on that wording, the ADR can describe the diagnostic by the information it provides.

Please add the `int32` bound for `UPLOAD_MAX_MB` to a system limits page: its maximum is 2147483647.

The proposed CI checks can confirm the one-byte-over-limit response and startup with `UPLOAD_MAX_MB=abc` once they exist. They are not listed as existing checks in the ADR.

The settings loader’s aggregation of all invalid settings and the move from the in-memory fake to MinIO are separate decisions: they affect all settings and the integration-test environment, respectively. Should each have its own ADR? The MinIO change would let integration tests exercise a real S3 API.

Would the platform team also like to record any alternatives considered for the upload limit and why they were rejected? The meeting notes do not identify any.
