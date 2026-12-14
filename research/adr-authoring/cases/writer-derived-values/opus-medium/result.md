### File: docs/adr/0001-refuse-uploads-over-upload-max-mb.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` with HTTP 413 before storing it

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: owns this record and decides its open points.
- Platform team, `<platform team account>`: approves R1 to R4.

## Context

`example/media-store` stores files that users upload over HTTP. `internal/upload` handles `POST /files`. The service
has no setting that limits the size of an upload.

`internal/config` reads the settings from environment variables. It parses each integer setting as a signed 32-bit
integer with `strconv.ParseInt(value, 10, 32)` and stores it in an `int32`. That type sets the largest value an
integer setting can hold. No schema or page of limits in the repository states that value.

## Decision

We will refuse an upload larger than a limit that `UPLOAD_MAX_MB` sets in megabytes. The service responds with HTTP
413 before it stores the body, and an invalid `UPLOAD_MAX_MB` stops the start.

### Terms

- **MB**: 1048576 bytes.
- **upload size**: the number of bytes in the body of a `POST /files` request.
- **upload limit**: the largest upload size the service accepts. R3 sets it.
- **stops the start**: the service process exits before it serves a request. `internal/config` meets a rule that uses
  this outcome by returning an error from the settings loader.

### Rules

#### Refusing an upload

- **R1** (`internal/upload`). When the upload size of a `POST /files` request is larger than the upload limit, the
  service responds with HTTP 413 and writes no byte of the request body to the object store.
- **R2** (`internal/upload`). When the service refuses a `POST /files` request under R1, it logs a record at `info`
  level with the message `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size and `<m>` is the
  upload limit, both in MB.

#### The `UPLOAD_MAX_MB` setting

- **R3** (`internal/config`). The upload limit is the value of `UPLOAD_MAX_MB` in MB. When `UPLOAD_MAX_MB` is unset,
  the upload limit is 25 MB.
- **R4** (`internal/config`). A value of `UPLOAD_MAX_MB` stops the start when it is not a whole number, when it is
  below 1, or when it is above the largest value the service accepts for an integer setting.

### Implementation notes

Adds no requirement. Check `Content-Length` before reading the body, and wrap the body in `http.MaxBytesReader` set to
the upload limit, so that a request without `Content-Length` is cut off at the limit as well. Compute the limit in
bytes as an `int64`: the largest `int32` value times 1048576 overflows an `int32` but fits in an `int64`.

Two tests are planned for CI. One uploads a file one byte over the upload limit and expects 413 (R1). The other starts
the service with `UPLOAD_MAX_MB=abc` and expects it to stop (R4). A test that uploads exactly the upload limit and
expects the file to be stored covers the other side of R1. Each test joins **Confirmation** once it lands.

### Justification

Refusing an upload before any byte reaches the object store spends no storage and leaves no partial object behind
(R1). A refusal is a client error that the service handles, so its log record is at `info` level and does not page
anyone (R2). Operators think about file sizes in megabytes, so the setting uses that unit (R3). A typo in
`UPLOAD_MAX_MB` stops the start, so the service never runs with a limit that nobody chose (R4).

### Alternatives considered

- **A1. Store the body, then compare the object size with the limit and delete the object.** Rejected by R1: the
  object store receives the bytes, and a failed delete leaves the object behind.
- **A2. Fall back to 25 MB when `UPLOAD_MAX_MB` is not a valid number.** Rejected by R4: the service would run with a
  limit that differs from the configured one, and nothing would show it.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` gets HTTP 413 for every upload larger than 25 MB (R3). A client
  that uploads larger files needs the setting raised before this change lands.

## Open points

- **O1.** Is an MB 1048576 bytes, as **Terms** assumes, or 1000000 bytes? `@media-lead` decides. Affects R1, R2, and
  R3, and the size of the file in the one-byte-over test.
- **O2.** Does any program match the text of the R2 log message, such as a log-based alert, a dashboard, or a saved
  query? If none does, R2 keeps only what the record must let its reader find, the upload size and the upload limit,
  and the wording moves to the code. `@media-lead` decides. Affects R2.
- **O3.** What does `<n>` in the R2 message hold when the request has no `Content-Length` and the service stops
  reading at the upload limit? Answers under consideration: the number of bytes read when the service stopped, or a
  fixed word such as `unknown`. `@media-lead` decides. Affects R2.
- **O4.** R4 assumes that 0 and negative values of `UPLOAD_MAX_MB` stop the start. The other answer under
  consideration is that 0 turns the limit off. `@media-lead` decides. Affects R3 and R4.
- **O5.** **Terms** assumes that the upload size counts the whole request body. Where `POST /files` takes a multipart
  body, the other answer under consideration is the size of the file part alone. `@media-lead` decides. Affects R1.
````

### Message to the user

I wrote `docs/adr/0001-refuse-uploads-over-upload-max-mb.md` and left it at `Proposed`. Open points O1 to O5 block acceptance. Each one changes what a test of R1 to R4 checks, so `@media-lead` needs to answer them before the record is accepted.

**Two items from the notes need records of their own.** Neither follows from a limit on upload size, and each would change for a different reason:

1. **Reporting invalid settings.** `loadSettings` collects every invalid setting into one error, and `main` logs that error at `error` level and exits. This applies to every setting, not only `UPLOAD_MAX_MB`. R4 here relies only on the outcome that the start stops.
2. **Running the integration tests against a MinIO container** instead of the in-memory fake, so that they exercise a real S3 API. This is a decision about how the service is tested.

Should I draft these as ADR-0002 and ADR-0003?

**The int32 limit.** I didn't copy 2147483647 into R4. That limit comes from parsing every integer setting as `int32`, so it isn't a decision about uploads. R4 refers to "the largest value the service accepts for an integer setting" instead. I suggest adding a page of limits, such as `docs/limits.md`, that states this range for all integer settings.

**The CI tests.** The two tests from the meeting go under **Implementation notes** for now. Under **Confirmation**, a rule only gets a check once the check exists, so each test moves there when it lands.

**Alternatives.** The notes didn't name any. I added A1 (store the file, then delete it) and A2 (fall back to the default on an invalid value) because R1 and R4 rule them out. Remove them if the meeting didn't discuss them.

Questions:

- What is the GitHub account of the platform team that approves this? The record shows `<platform team account>` for now.
- Do you want a reading guide in `docs/adr/README.md`? It would map the layers (`internal/upload`, `internal/config`, and so on) to their paths. It would also commit the team to ending every commit message and pull request description that changes code under those paths with `Implements:` and `Defers:` trailers naming ADR rules. Without a guide, the records still have numbered rules, but no change has to carry the trailers.
