### File: docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` with HTTP 413 before storing it

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: approves R1 to R5.
- Platform team: approves R1 to R5.

## Context

The service stores files that users upload with `POST /files`, which `internal/upload` handles. The service has no
setting that limits the size of an upload.

`internal/config` reads the settings from environment variables in `loadSettings`. It parses each integer setting
with `strconv.ParseInt(value, 10, 32)` and stores it in an `int32`, so an integer setting can be at most 2147483647.

RFC 9110 defines status 413 (Content Too Large) for a request whose content is larger than the server is willing to
process.

## Decision

We will refuse with HTTP 413 an upload larger than the limit set in megabytes by `UPLOAD_MAX_MB`, before any of its
body is stored. The default limit is 25 MB.

### Terms

- **upload**: a `POST /files` request.
- **upload size**: the number of bytes in the request body of an upload.
- **upload limit**: the largest upload size the service accepts. R3 and R4 set it.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When the upload size of an upload is larger than the upload limit, the `POST /files` handler
  responds with HTTP 413 and writes none of the request body to the object store.
- **R2** (`upload`). When the `POST /files` handler refuses an upload under R1, it writes a log record at `info` level
  with the message `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size and `<m>` is the upload
  limit, both in megabytes.

#### The `UPLOAD_MAX_MB` setting

- **R3** (`config`). The upload limit is the value of `UPLOAD_MAX_MB` in megabytes, where one megabyte is 1048576
  bytes.
- **R4** (`config`). When `UPLOAD_MAX_MB` is absent from the environment, the upload limit is 25 megabytes.
- **R5** (`config`). A value of `UPLOAD_MAX_MB` that is not a base-10 integer from 1 to 2147483647 stops the start.
  The empty value is not such an integer.

### Implementation notes

Adds no requirement. Compute the limit in bytes as an `int64`: 2147483647 MB is 2251799812636672 bytes, which an
`int32` cannot hold. Where the request carries `Content-Length`, compare it with the limit before reading the body.
Where it does not, wrap the body in `http.MaxBytesReader` with the limit in bytes, and finish reading the body before
the first write to the object store.

Two tests are planned for CI. One uploads a body one byte larger than the upload limit and expects 413 (R1). The other
starts the service with `UPLOAD_MAX_MB=abc` and expects it to exit before it serves a request (R5). Each joins
**Confirmation** when it lands.

### Justification

Refusing an upload before any of its body reaches the object store means no oversized object has to be found and
deleted later (R1). Status 413 is the status HTTP defines for this case, so clients and proxies already handle it (R1).
An `info` record lets an operator see which uploads were refused and against which limit without raising the log level
(R2). A limit in whole megabytes keeps the setting short to write (R3). The range of R5 is the range that `loadSettings`
already accepts for an integer setting. Stopping the start on a bad value makes a typo fail at deploy instead of
running with a limit nobody chose (R5).

### Alternatives considered

- **A1. Store the upload, then delete the object when it turns out to be larger than the limit.** Rejected by R1: the
  oversized body reaches the object store.
- **A2. Fall back to the default of 25 MB, or clamp to 2147483647, when `UPLOAD_MAX_MB` is invalid.** Rejected by R5:
  the service would run with a limit that the operator did not set.
- **A3. Set the limit in bytes, with a setting such as `UPLOAD_MAX_BYTES`.** A byte count is longer to write, and no
  user needs a limit finer than a megabyte.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 MB (26214400 bytes) after the
  upgrade (R4).
- A limit that is not a whole number of megabytes, such as 1.5 MB, cannot be set (R3).
- A deployment with a mistyped `UPLOAD_MAX_MB` does not start (R5).
- For an upload without `Content-Length`, the service has to hold up to the upload limit of body before it writes any
  of it to the object store (R1).

## Open points

- **O1.** Should `UPLOAD_MAX_MB=0` and a negative value stop the start, or should 0 mean "no limit" or "refuse every
  non-empty upload"? The record assumes that both stop the start. `@media-lead` decides. Affects R5.
- **O2.** Is a megabyte 1048576 bytes or 1000000 bytes? The record assumes 1048576. `@media-lead` decides. Affects R1
  and R3, and the byte count of the planned test for R1.
- **O3.** Is the upload size the whole request body, or only the file part of a multipart body? The record assumes the
  whole body. `@media-lead` decides. Affects R1.
- **O4.** Does any program, such as a log alert or a dashboard query, match the text `file too large: got <n> MB,
  limit <m> MB`? If one does, R2 keeps the text. If none does, R2 requires only a record at `info` level that names
  the upload size and the upload limit, and the code chooses the wording. The platform team answers. Affects R2.
- **O5.** What does `<n>` hold in the R2 message? The upload size is rarely a whole number of megabytes, and for an
  upload without `Content-Length` the handler stops reading once the size passes the limit, so it never learns the full
  size. The answers under consideration: round up to whole megabytes, print one decimal place, or print the bytes read
  so far with a marker that the upload was larger. `@media-lead` decides. Affects R2.
````

### Message to the user

I wrote the record as `docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md`. It's the first record in the repository, so it uses `docs/adr/` and number 0001.

**Status stays `Proposed`.** The platform team approved the decision, but these open points still block acceptance:

- **O1:** whether 0 and negative values of `UPLOAD_MAX_MB` stop the start.
- **O2:** whether a megabyte is 1048576 or 1000000 bytes.
- **O3:** whether the upload size counts the whole request body or only the file part.
- **O4:** whether any program matches the log text.
- **O5:** what `<n>` holds in the log message.

Where the notes left something open, I wrote the rule as if the assumption held and named the assumption in the open point. Once they're answered, add the Date heading and set the status to `Accepted`.

**Two parts of the notes are separate decisions, so I left them out of this record.** I propose a record for each:

- **Collecting every invalid setting into one error:** `loadSettings` returns them together, and `main` logs that error at `error` level before it exits. This covers every setting, not only the upload limit, and it changes for different reasons. R5 here only requires that a bad `UPLOAD_MAX_MB` stops the start. Naming the bad setting in the error should be part of the config record, not this one.
- **Running the integration tests against a MinIO container instead of the in-memory fake:** this is a decision about how the system is tested, and it's independent of the upload limit.

Shall I write both records?

**Confirmation is empty.** Neither CI test exists yet: the upload one byte over the limit, and the start with `UPLOAD_MAX_MB=abc`. I described them under **Implementation notes**. Each one goes under **Confirmation** when it lands, which is still allowed after the record is accepted.

**Alternatives A1 to A3 are mine,** not from the meeting. I added them because R1 and R5 exclude the first two. Please confirm them or tell me what the team actually considered.

Questions:

1. Which GitHub team should approve for the platform team, for example `@example/platform`? I listed it only as "Platform team".
2. Do you want a reading guide in `docs/adr/README.md`? It maps the rule layers (`upload` for `internal/upload`, `config` for `internal/config`) to paths. It also commits the team to ending every commit message and pull request description that touches those paths with `Implements:` and `Defers:` trailers that name the rules. Without it, the record still has numbered rules, and changes don't need the trailers.
