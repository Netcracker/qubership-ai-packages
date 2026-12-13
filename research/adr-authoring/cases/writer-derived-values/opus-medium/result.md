### File: docs/adr/0001-upload-size-limit.md

````markdown
# Refuse uploads larger than `UPLOAD_MAX_MB` with HTTP 413

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: approves R1 to R5.
- Platform team, `<platform team account>`: approves R1 to R5.

## Context

`example/media-store` is a Go service that stores the files users upload over HTTP. `internal/upload` handles
`POST /files` and writes the request body to the object store.

`internal/config` reads the settings from environment variables in `loadSettings`. It parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`. The largest value of an integer setting is 2147483647.

## Decision

We will refuse a `POST /files` upload that is larger than a limit set in megabytes by `UPLOAD_MAX_MB`. The service
responds with HTTP 413 before it stores any of the upload.

### Terms

- **upload**: the bytes of the body of a `POST /files` request after the chunked transfer coding is removed.
- **upload limit**: the number of bytes that R3 and R4 set.
- **stops the start**: the service process exits before it serves any request. `loadSettings` meets a rule that
  requires this by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When an upload is larger than the upload limit, the service responds to the `POST /files` request
  with HTTP 413 before it writes any byte of that upload to the object store.
- **R2** (`upload`). When the service refuses a `POST /files` request under R1, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level. `<n>` is the size of the upload in megabytes, and `<m>` is
  the value of `UPLOAD_MAX_MB` that applies.

#### The `UPLOAD_MAX_MB` setting

- **R3** (`config`). The upload limit is the value of `UPLOAD_MAX_MB` multiplied by 1048576 bytes.
- **R4** (`config`). When `UPLOAD_MAX_MB` is not set, the upload limit is 25 megabytes (26214400 bytes).
- **R5** (`config`). When `UPLOAD_MAX_MB` is set to any value other than a decimal integer from
  `<lowest accepted value>` to 2147483647, the service stops the start.

### Implementation notes

Adds no requirement. Compute the limit in bytes as an `int64`, because 2147483647 multiplied by 1048576 overflows an
`int32`. Refuse a request whose `Content-Length` is larger than the limit before reading the body. Read a body without
`Content-Length` through `http.MaxBytesReader` into a temporary buffer or file. Write it to the object store only after
the reader reaches the end of the body within the limit.

When the tests planned for CI land, they join **Confirmation**. One test uploads a file one byte over the limit and
expects HTTP 413 (R1). The other starts the service with `UPLOAD_MAX_MB=abc` and expects the process to exit (R5).

### Justification

When the service refuses an oversized upload before the first write, the object store never holds part of it. No
object is left to delete (R1). A refused upload is a client error that the service handles, so the log record uses
`info` level and not `error` (R2). The upper bound of `UPLOAD_MAX_MB` is the range that `loadSettings` accepts for every
integer setting (R5). A mistyped value stops the start, so the service never runs with a limit that the operator did not
choose (R5).

### Alternatives considered

- **A1. Fall back to the default of 25 when `UPLOAD_MAX_MB` is not a number or is out of range.** Rejected by R5: the
  service would run with a limit the operator did not set, and nothing would report the mistake until uploads failed.
- **A2. Store the upload, then delete the object when it turns out to be larger than the limit.** Rejected by R1: the
  object store receives the bytes, and a failed delete leaves the object behind.

## Consequences

Positive:

- A refused upload costs no write to the object store and no cleanup after it (R1).

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 megabytes after the upgrade
  (R4). A test that uploads 26214401 bytes with `UPLOAD_MAX_MB` unset shows this.
- R1 rules out streaming an upload without `Content-Length` straight into the object store. The service has to hold up
  to the upload limit of each such upload elsewhere before the first write.

## Open points

- **O1.** Does a megabyte in `UPLOAD_MAX_MB` mean 1048576 bytes or 1000000 bytes? R3 and R4 assume 1048576. `@media-lead`
  decides. This affects R3, R4, and the size the one-byte-over test sends.
- **O2.** What is the lowest accepted value of `UPLOAD_MAX_MB`? The candidates are 1, and 0, which would refuse every
  non-empty upload. `@media-lead` decides. This affects R5.
- **O3.** Does any program, such as a log alert or a dashboard query, match the text
  `file too large: got <n> MB, limit <m> MB`? If yes, R2 keeps the text. If no, R2 requires only that the record names
  the size of the upload and the limit, and the wording moves to the code. `@media-lead` and the platform team decide.
  This affects R2.
- **O4.** What does `<n>` in R2 hold? The service stops reading an upload without `Content-Length` once it passes the
  limit, so its full size is unknown. Also, a whole number of megabytes can print the same value as the limit. The
  candidates are the declared `Content-Length` when it is present and otherwise the bytes read up to the refusal, or a
  size with a fractional part, or a size in bytes. `@media-lead` decides. This affects R2.
````

### Message to the user

I drafted `docs/adr/0001-upload-size-limit.md` as the first record in the repository. Its status is `Proposed` because four open points block acceptance:

- **O1:** a megabyte is 1048576 or 1000000 bytes.
- **O2:** the lowest accepted value of `UPLOAD_MAX_MB`.
- **O3:** whether any alert or query matches the log text.
- **O4:** what `<n>` holds when the upload has no `Content-Length`.

Questions for you:

1. **Platform team account:** what GitHub account or team handle should replace `<platform team account>` under **Participants and approvers**?
2. **Two more decisions in the notes:** these don't follow from the upload limit. Each has its own reason to change, so I'd put each in its own record. Shall I write them?
   - **Invalid settings:** `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before exiting. This covers every setting, not just `UPLOAD_MAX_MB`. That record would also be the place to require that the error names the setting at fault. I didn't add that requirement to this record.
   - **Integration tests:** the tests in `test/integration` move from the in-memory fake to a MinIO container, so they run against a real S3 API.
3. **Reading guide:** should I add one in `docs/adr/README.md`, with a short paragraph in the agent instructions that points to it? It maps the service's components to their paths and states which record statuses bind a change. It also commits the team to ending every commit message and pull request description that changes the mapped code with `Implements:` and `Defers:` trailers that name the rules. Without the guide, the records still carry numbered rules, but no change owes the trailers.

The two CI tests from the meeting are in **Implementation notes** for now. A record lists a check under **Confirmation** only once the check exists, so they move there when they land.
