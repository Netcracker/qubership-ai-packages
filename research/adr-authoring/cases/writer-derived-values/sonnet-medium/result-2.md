### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse uploads larger than a configurable size limit

## Status

Proposed

## Context

The service stores files that users upload through `POST /files`. `internal/upload` handles the request, and
`internal/config` reads the service's settings from environment variables.

## Decision

We will refuse an upload that is larger than a size limit, which the operator can set in megabytes, before the service
stores it.

### Terms

- **upload size**: the number of bytes in the uploaded file.
- **megabyte (MB)**: `<bytes per MB>` bytes (O1).
- **upload limit**: the largest upload size that `POST /files` does not refuse as too large, as R2 sets it.
- **stops the start**: the process exits before it serves a request. A settings parser meets this by returning an error.

### Rules

#### Upload requests

- **R1** (`upload`). `POST /files` answers an upload whose upload size is larger than the upload limit with HTTP 413,
  and writes no part of that upload to the object store.

#### Configuration

- **R2** (`config`). `UPLOAD_MAX_MB` sets the upload limit in megabytes. Where `UPLOAD_MAX_MB` is unset, the upload
  limit is 25 MB, including in an installation that is being upgraded.
- **R3** (`config`). A value of `UPLOAD_MAX_MB` that is not an integer, or that is larger than the largest value the
  setting can hold, stops the start.

#### Logging

- **R4** (`upload`). When `POST /files` refuses an upload as larger than the upload limit, the service logs
  `file too large: got <n> MB, limit <m> MB` at `info` level, where `<n>` is the upload size and `<m>` is the upload
  limit.

### Implementation notes

Adds no requirement.

- Compute the upload limit in bytes as an `int64`, because the product of the setting and the megabyte size can
  overflow an `int32`.
- Check the size before the first write to the object store. A request can omit `Content-Length`, so count the bytes as
  you read them too. If the body also carries multipart framing, its length is larger than the upload size.
- Add two CI tests: one uploads a file one byte larger than the upload limit and expects 413, and one starts the service
  with `UPLOAD_MAX_MB=abc` and expects the process to exit.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` gets a 25 MB limit on upgrade (R2), so a client that sends a larger
  file receives HTTP 413.

## Open points

- **O1.** How many bytes is one megabyte: 1000000 or 1048576? The platform team decides. Affects R1, R2, and R4.
- **O2.** Does a program, such as an alert or a dashboard query, match the text of the log message in R4? If one does,
  the text stays in the rule. If none does, the rule requires only the `info` level, the upload size, and the upload
  limit, and the wording belongs in the code. `@media-lead` decides. Affects R4.
- **O3.** What is `<n>` in the log message? It can be rounded up or down to whole megabytes, or carry a fraction.
  Rounding down logs `got 25 MB, limit 25 MB` for a file one byte over a 25 MB limit. The service also needs a rule for
  an upload that it refuses before it knows the full size: read the rest of the body to count it, or log another value.
  `@media-lead` decides. Affects R4.
````

### Message to the user

I wrote ADR-0001 as `Proposed`. It covers only the upload size limit.

**Questions that block acceptance**
- **ADR-0001 O1:** Is one megabyte 1000000 or 1048576 bytes? The one-byte-over test depends on it.
- **ADR-0001 O2:** Does anything match the log text, such as an alert or a dashboard query?
- **ADR-0001 O3:** What should `<n>` show, especially when the service stops reading before it knows the full size?

**Other questions**
- Has the platform team already approved this, and on what date? Once the open points are closed, that date lets the status move to `Accepted`.
- What should `0` or a negative `UPLOAD_MAX_MB` do? The notes don't say, so no rule covers it. I suggest stopping the start, which would extend ADR-0001 R3.
- Why is the limit needed, and why 25 MB? The notes give no reason, so the record states none.

**Two decisions I suggest recording separately**
Each can change for its own reasons, so I left both out of ADR-0001. Should I write them?
- **Report all invalid settings at once:** `loadSettings` returns every invalid setting in one error, and `main` logs it at `error` level before it exits. This applies to all settings, not only the upload limit.
- **Run integration tests against MinIO:** the tests in `test/integration` move from the in-memory fake to a MinIO container, to exercise a real S3 API.

**What I placed elsewhere or left out**
- **CI tests:** they are under "Implementation notes". Add them to a "Confirmation" section once they exist.
- **The maximum of 2147483647:** it comes from the `int32` type, so ADR-0001 R3 doesn't copy the number. I suggest a limits page, such as `docs/limits.md`, stating that `UPLOAD_MAX_MB` is an `int32` with a maximum of 2147483647.
- **Owner and approvers:** the repository has no records or guide that ask for these fields, so `@media-lead` appears only as the person deciding ADR-0001 O2 and ADR-0001 O3.
- **"Stored":** I read it as written to the object store, so a temporary local file is allowed under ADR-0001 R1.

**Optional reading guide:** do you want one in `docs/adr/README.md`, so changes can be checked against these rules? It would commit the team to ending every commit message and pull request description for the mapped code with `Implements` and `Defers` trailers, where they apply.
