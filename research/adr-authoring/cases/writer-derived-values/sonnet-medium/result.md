### File: docs/adr/0001-limit-the-size-of-uploads.md

````markdown
# Refuse uploads larger than a configurable limit with HTTP 413

## Status

Proposed

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`. `internal/config` reads
the settings from environment variables.

## Decision

We will refuse an upload that is larger than a limit set by the operator, before the service stores it.

### Terms

- **upload**: the file that a client sends in a `POST /files` request.
- **upload size**: the number of bytes in the file, without the rest of the request body.
- **upload limit**: the largest upload size that the service accepts.
- **megabyte** (MB): `<bytes per megabyte>` bytes (O1).
- **stops the start**: the process exits before it serves a request. `internal/config` meets a rule with this outcome by
  returning an error.

### Rules

#### Upload limit

- **R1** (`internal/upload`). When the upload size is larger than the upload limit, the service refuses the upload with
  HTTP 413 and writes none of it to the object store.

#### Setting

- **R2** (`internal/config`). `UPLOAD_MAX_MB` sets the upload limit in megabytes. When `UPLOAD_MAX_MB` is not set, the
  upload limit is 25 MB, on a new installation and on an upgraded one.
- **R3** (`internal/config`). A value of `UPLOAD_MAX_MB` that is not a whole number, or that is larger than the setting
  can hold, stops the start.

#### Logging

- **R4** (`internal/upload`). When the service refuses an upload under R1, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level, where `<n>` is the upload size and `<m>` is the upload
  limit.

### Implementation notes

Adds no requirement.

- Convert the upload limit to bytes in `int64` arithmetic, because the product can overflow an `int32`.
- `Content-Length` and `http.MaxBytesReader` measure the whole request body. Count the bytes of the file to get the
  upload size.
- R4 logs the upload size, so keep counting after the file passes the limit, and discard the remaining bytes.
- In CI, upload a file one byte larger than the upload limit and expect HTTP 413.
- In CI, start the service with `UPLOAD_MAX_MB=abc` and expect the process to exit before it serves a request.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses uploads over 25 MB after an upgrade (R2). An operator who
  needs larger uploads has to set `UPLOAD_MAX_MB`.

## Open points

- **O1.** How many bytes is one megabyte: 1000000 or 1048576? `@media-lead` decides. Affects R1, R2, and R4.
- **O2.** Does any program, such as a log alert or a dashboard query, match the text of the message in R4?
  `@media-lead` decides. If one does, R4 keeps the exact text. If none does, R4 requires only an `info` record that
  gives the upload size and the upload limit, and the wording belongs in the code.
````

### Message to the user

I drafted ADR-0001 as `Proposed`. It can't be accepted until these two points are settled:

- **ADR-0001 O1:** is a megabyte 1000000 or 1048576 bytes?
- **ADR-0001 O2:** does any program match the `file too large` log message?

**Left out of the record.** These two decisions have their own reasons to change, so I suggest a separate record for each. Should I write them?

- **"Report every invalid setting in one error at start":** this covers `loadSettings` collecting all errors and `main` logging them at `error` level. It applies to every setting, not only the upload limit.
- **"Run integration tests against a MinIO container":** this is a decision about how the service is tested.

**Placed differently from the notes:**

- **CI tests:** they are under Implementation notes because they check ADR-0001 R1 and ADR-0001 R3 and add no new requirement. Once the tests exist, list them under a Confirmation heading.
- **Maximum value of `UPLOAD_MAX_MB`:** the record doesn't repeat 2147483647, which comes from the `int32` type. I suggest documenting the number and the type on a page of limits, such as `docs/limits.md`.
- **Owner and approvers:** the repository has no records or guide that ask for these fields, so I omitted the headings for `@media-lead` and the platform team. I can add them if you want them.

**Also worth checking:**

- **Log message:** if `<n>` and `<m>` are whole megabytes and `<n>` is rounded down, a file one byte over the limit logs `got 25 MB, limit 25 MB`. Rounding `<n>` up avoids that.
- **Reason for the limit:** the notes don't say why the team wants one, or why the default is 25. If you tell me, I'll add it so approvers and later maintainers can weigh it.
- **Checking changes against the rules:** do you want a `docs/adr/README.md` guide for this? It would commit every change to the mapped code to ending its commit message and pull request description with `Implements` and `Defers` trailers, where they apply.
