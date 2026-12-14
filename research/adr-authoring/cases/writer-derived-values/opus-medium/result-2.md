### File: docs/adr/0001-upload-size-limit.md

````markdown
# Refuse uploads larger than `UPLOAD_MAX_MB` with HTTP 413 before storing them

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves R1 to R5.

## Context

`example/media-store` is a Go service that stores the files users upload over HTTP. `internal/upload` handles
`POST /files` and writes each file to an object store.

`internal/config` reads the settings from environment variables in `loadSettings`. It parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`. That allows values from -2147483648 to 2147483647.

HTTP defines status 413 (Content Too Large) for a request whose content is larger than the server will process
(RFC 9110, section 15.5.14).

## Decision

We will refuse an upload whose body is larger than a limit set in megabytes by `UPLOAD_MAX_MB`, default 25, with HTTP
413 and before any of its body is stored.

### Terms

- **upload**: a `POST /files` request that `internal/upload` handles.
- **body size**: the number of bytes the service would store for an upload, after any transfer encoding, such as
  chunked, is removed.
- **upload limit**: the largest body size the service accepts, as R1 and R2 set it.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### The upload limit

- **R1** (`config`). The service reads the upload limit from `UPLOAD_MAX_MB` as a number of megabytes, where one
  megabyte is 1000000 bytes.
- **R2** (`config`). Where `UPLOAD_MAX_MB` is not set in the environment, the upload limit is 25 megabytes (25000000
  bytes).
- **R3** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal integer, that is less than 1, or that is greater
  than the largest value `docs/limits.md` gives for an integer setting stops the start, and the error names
  `UPLOAD_MAX_MB`.

#### Refusing an upload

- **R4** (`upload`). When the body size of an upload exceeds the upload limit, the service answers the upload with HTTP
  status 413 and stores no part of its body in the object store.
- **R5** (`upload`). When the service refuses an upload under R4, it writes a log record at `info` level with the text
  `file too large: got <n> MB, limit <m> MB`, where `<n>` is the body size and `<m>` is the upload limit, both in
  megabytes.

### Implementation notes

Adds no requirement. Where an upload declares a `Content-Length` above the upload limit, refuse it before reading the
body. Otherwise, read the body through `http.MaxBytesReader` set to the upload limit. Buffer it, for example in a
temporary file, and write it to the object store only after the whole body has been read. A streaming write or a
multipart upload to the object store would already have stored parts of an oversized body when the limit is reached.

Compute the limit in bytes as an `int64`, because 2147483647 megabytes does not fit an `int32` once it is converted to
bytes. In the log record, round `<n>` up, so that a body one byte over a 25 MB limit is not reported as 25 MB.

Two tests would confirm the rules. An integration test can upload a file one byte larger than the upload limit, expect
413, and check that the object store holds no object for it (R4). A test can start the service with
`UPLOAD_MAX_MB=abc` and expect the process to exit (R3). Each test joins **Confirmation** once it lands.

### Justification

A fixed upper bound on the body size keeps one client from filling the object store or tying up the service with one
file. 413 is the status HTTP defines for this case, so clients and proxies handle it without special code (R4).
Refusing before any part is stored avoids writes the service would then have to delete, and leaves no partial object
behind if the service stops between the two steps (R4).

An invalid `UPLOAD_MAX_MB` stops the start, because the alternative, a fallback to the default, would run the service
with a limit the operator did not choose and with nothing to show it (R3). A limit below 1 MB would refuse almost every
upload (R3).

A refused upload is an expected result of a client's input, not a fault of the service, so its log record is at `info`
level (R5).

### Alternatives considered

- **A1. Store the body, then delete the object when it is too large.** Rejected by R4: the service writes bytes it then
  has to remove, and a crash between the write and the delete leaves the object in the store.
- **A2. Refuse only on a declared `Content-Length` above the limit.** Rejected by R4: a chunked body declares no length,
  and a client can declare a length smaller than the body it sends.
- **A3. Set the limit in bytes, as `UPLOAD_MAX_BYTES`.** Rejected by R1: an integer setting in `loadSettings` is an
  `int32`, so a limit in bytes could not exceed just under 2 GiB (2147483647 bytes).

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload with a body size above 25000000 bytes after
  the upgrade (R2). The integration test for R4 shows the 413.
- A deployment with a mistyped `UPLOAD_MAX_MB` fails to start instead of running with the default (R3).
- The service holds an upload without a declared length in a buffer until the whole body has arrived, because R4 allows
  no write before the size is known.

## Open points

- **O1.** Is a megabyte 1000000 bytes or 1048576 bytes? The record assumes 1000000, the literal meaning of "megabyte".
  `@media-lead` decides with the platform team. Affects R1, R2, R4, and R5.
- **O2.** What does a value of 0 or below mean for `UPLOAD_MAX_MB`? The record assumes that it stops the start. The
  other answers under consideration are that 0 refuses every upload, or that 0 turns the limit off. `@media-lead`
  decides. Affects R3.
- **O3.** Does a program, such as an alert or a saved log query, match the text `file too large: got <n> MB, limit <m>
  MB`? If one does, R5 keeps the text. If none does, R5 requires only a log record at `info` level that names the body
  size and the upload limit, and the wording moves to the code. `@media-lead` decides. Affects R5.
- **O4.** What is `<n>` for an upload without `Content-Length`, which the service refuses as soon as it has read one
  byte more than the limit? The answers under consideration are the number of bytes read when the service refused it,
  or a record that says only that the body exceeds the limit. `@media-lead` decides. Affects R5.
````

### Message to the user

I wrote `docs/adr/0001-upload-size-limit.md`. This is the repository's first record, so it uses `docs/adr/` and the full template.

**The record stays `Proposed`.** The platform team approves it, but it has four open points, and a record can't be `Accepted` while any are open:

- **O1:** is a megabyte 1000000 or 1048576 bytes?
- **O2:** what does a value of 0 or below mean?
- **O3:** does any program match the log text?
- **O4:** what is `<n>` for an upload with no `Content-Length`?

I wrote the rules on an assumed answer for each.

**Two items from the notes are separate decisions.** Each has a different reason to change from the upload limit, so I left them out of this record. Should I write a record for each?

- `loadSettings` collects every invalid setting into one error, and `main` logs that error at `error` level before it exits. This covers all settings, not just uploads.
- The integration tests in `test/integration` move from the in-memory fake to a MinIO container. This decides how the system is tested.

**The two CI tests aren't rules.** Each one only tests another rule: the one-byte-over upload tests R4, and `UPLOAD_MAX_MB=abc` tests R3. They're described in **Implementation notes**, and each gets a **Confirmation** entry once it lands.

**The `int32` bound isn't copied into the record.** The 2147483647 maximum comes from how `loadSettings` parses every integer setting, not from a decision about uploads. R3 points to `docs/limits.md` for the bound, but that file doesn't exist yet. Should I add it, with the -2147483648 to 2147483647 range of an integer setting, in the same change?

Questions:

1. What is the platform team's GitHub account or team handle for **Participants and approvers**?
2. Why was 25 MB chosen as the default? The notes give no reason, so the Justification doesn't give one for R2.
3. Should I add a reading guide (`docs/adr/README.md`) and point to it from the agent instructions? Doing so commits the team to one process: every commit message and pull request description that changes code under the mapped paths would end with `Implements:` and `Defers:` trailers. Without a guide, the record still has numbered rules, and no change has to carry the trailers.
