### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse uploads larger than a configurable size limit

## Status

Proposed

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`, and `internal/config`
reads the service's settings from environment variables.

## Decision

We will refuse an upload that is larger than a limit set by `UPLOAD_MAX_MB`, before the service stores it, and log the
refusal.

### Terms

- **upload**: a file that a client sends with `POST /files`. Its size is the number of bytes in the file.
- **limit**: the largest size of an upload that the service accepts.
- **megabyte**: `<bytes per megabyte>` bytes.
- **stops the start**: the process exits before it serves a request. A settings loader meets it by returning an error.

### Rules

#### Setting

- **R1** (`config`). `UPLOAD_MAX_MB` sets the limit in megabytes. When `UPLOAD_MAX_MB` is unset, the limit is 25
  megabytes. A value of `UPLOAD_MAX_MB` that is not a whole number, or that is too large for the setting, stops the
  start.

#### Refusal

- **R2** (`upload`). `POST /files` refuses an upload larger than the limit with HTTP 413 and stores none of it.
- **R3** (`upload`). When the service refuses an upload because it is larger than the limit, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level, where `<n>` is the size of the upload and `<m>` is the
  limit.

### Implementation notes

Adds no requirement.

- Check the size before you write to the object store, for example by first copying the upload to a temporary file.
- `Content-Length` can include more than the file, such as multipart framing. Count the bytes of the file instead.
- Add a CI test that uploads a file one byte over the limit and expects HTTP 413.
- Add a CI test that starts the service with `UPLOAD_MAX_MB=abc` and expects the start to stop.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses files larger than 25 megabytes (R1, R2).
- To log the size of a refused upload, the service has to receive or otherwise determine the whole size, even after the
  upload has passed the limit (R3).

## Open points

- **O1.** How many bytes is a megabyte: 1000000 or 1048576? `@media-lead` decides. Affects R1, R2, and R3.
- **O2.** Does any program, such as an alert or a log-based metric, match the text of the log message in R3? If one
  does, the text stays in R3. If none does, R3 requires only an `info` log that gives the size of the upload and the
  limit. `@media-lead` decides. Affects R3.
````

### Message to the user

I drafted the record for the upload limit as `Proposed`. It can't be `Accepted` until these two questions are settled:

- **ADR-0001 O1:** is a megabyte 1000000 or 1048576 bytes? The one-byte-over test depends on the answer.
- **ADR-0001 O2:** does anything match the text of the `file too large` log message? If not, the exact wording belongs in the code rather than in the record.

Has the platform team already signed off, or are they the team that still has to approve? If they have signed off, set `Accepted` and add the date once both questions are answered.

**Left out of this record**

- **Reporting all invalid settings at once:** this covers every setting, not only the upload limit. I suggest a separate record, "Report every invalid setting in one startup error", which would include the `error` log in `main`.
- **Moving integration tests to MinIO:** this is a separate testing decision. I suggest "Run integration tests against a MinIO container". Should I write either or both?
- **The number 2147483647:** it comes from the `int32` type, so ADR-0001 R1 says only "too large for the setting". I suggest documenting the bound and its type on a page of limits, such as `docs/limits.md`.
- **The two CI tests:** they are in the implementation notes. Add them under a Confirmation section once they exist.
- **Owner and approvers:** the repository has no records or guide that asks for these fields. Mention `@media-lead` and the platform team's approval in the pull request, or tell me to add the headings.

**Check these readings**

- I read "not a number" as "not a whole number", so `2.5` stops the start.
- The limit applies to the file's size, not the whole request body.
- The notes don't cover zero or negative values, so no rule does.
- With rounding, a file one byte over the limit could log `got 25 MB, limit 25 MB`. Decide whether that is acceptable.

**Reading guide**

Do you want a guide at `docs/adr/README.md`, with a short pointer to it in the agent instructions? It would commit the team to ending every commit message and pull request description for changes to the mapped code with `Implements:` and `Defers:` trailers. I haven't added it.
