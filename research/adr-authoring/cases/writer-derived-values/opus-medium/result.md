### File: docs/adr/0001-upload-size-limit.md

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

`example/media-store` is a Go service that stores the files that users upload over HTTP. `internal/upload` handles
`POST /files` and writes the body of each request to the object store.

`internal/config` reads the service's settings from environment variables in `loadSettings`. It parses each integer
setting with `strconv.ParseInt(value, 10, 32)` and stores the result in an `int32`. The largest value an integer
setting can hold is therefore 2147483647. No schema or page of limits in the repository records this bound.

The integration tests in `test/integration` run against an in-memory fake of the object store.

## Decision

We will refuse a `POST /files` upload whose size exceeds a limit set in megabytes by `UPLOAD_MAX_MB`, with HTTP 413,
before any byte of its body is stored.

### Terms

- **upload**: the body of a `POST /files` request.
- **size of an upload**: the number of bytes in the body of the request after the chunked transfer coding is removed
  and before any content coding is decoded.
- **upload limit**: the value of `UPLOAD_MAX_MB` multiplied by 1048576, in bytes.
- **stored**: written to the object store. A body is stored once any of its bytes is written there.
- **stops the start**: the process exits with a nonzero status before it serves a request. `loadSettings` meets this by
  returning an error.

### Rules

#### Refusing an upload

- **R1** (`internal/upload`). When the size of an upload exceeds the upload limit, the service responds to the
  `POST /files` request with HTTP status 413, and no byte of the upload is stored.
- **R2** (`internal/upload`). When the service refuses an upload under R1, it writes one log record at `info` level.
  The record names the upload limit. Where the request declares the size of the upload in `Content-Length`, the record
  also names that size.
- **R3** (`internal/upload`). The text of the log record of R2 is `file too large: got <n> MB, limit <m> MB`, where
  `<n>` is the size of the upload in megabytes and `<m>` is the value of `UPLOAD_MAX_MB`.

#### The setting

- **R4** (`internal/config`). The service reads the upload limit in megabytes from the environment variable
  `UPLOAD_MAX_MB`. Where `UPLOAD_MAX_MB` is not set or is set to the empty string, its value is 25.
- **R5** (`internal/config`). A value of `UPLOAD_MAX_MB` stops the start where the value is not a decimal integer, is
  less than 1, or is larger than the largest value an integer setting of `internal/config` can hold.

### Implementation notes

Adds no requirement. Refuse a request whose `Content-Length` exceeds the upload limit before reading its body. For a
request without `Content-Length`, wrap the body in `http.MaxBytesReader` with the upload limit, and read it fully
before writing to the object store, or write it to the object store in a way that discards a partial object. Compute the
upload limit in `int64`, because 2147483647 multiplied by 1048576 does not fit in an `int32`.

Two CI tests are planned. One uploads a file one byte larger than the upload limit and expects 413, and the in-memory
fake of the object store can show that nothing was written (R1). The other starts the service with `UPLOAD_MAX_MB=abc`
and expects the process to exit before it serves a request (R5). Each test gets an entry under **Confirmation** when it
lands.

### Justification

Refusing before any byte is stored keeps oversized bodies out of the object store. Storing a body first and deleting it
afterwards would still write the bytes and would leave them behind if the delete fails (R1). An operator who sees
refused uploads needs to find the limit that refused them and the size that the client sent (R2). A value of
`UPLOAD_MAX_MB` that the service cannot use stops the start. Otherwise a typo would leave the service running with a
limit that nobody chose (R5).

### Alternatives considered

- **A1. Store the body, then delete the object when its size exceeds the limit.** Rejected by R1: the bytes reach the
  object store before the service refuses the upload.
- **A2. Fall back to the default of 25 when `UPLOAD_MAX_MB` is not a valid number.** Rejected by R5: the service would
  start with a limit the operator did not set.

## Consequences

Negative:

- An installation that leaves `UPLOAD_MAX_MB` unset gets an upload limit of 25 MB on upgrade (R4). After the upgrade,
  the service refuses every upload larger than 25 MB with 413 (R1). The test that uploads a file one byte larger than
  the upload limit shows this case.
- An invalid value of `UPLOAD_MAX_MB` takes the whole service down at start, rather than only the upload endpoint (R5).

## Open points

- **O1.** Does a megabyte in `UPLOAD_MAX_MB` mean 1048576 bytes or 1000000 bytes? The record assumes 1048576 bytes in
  the term **upload limit**. `@media-lead` decides. Affects R1, R2, and R3.
- **O2.** What happens when `UPLOAD_MAX_MB` is 0 or negative, and when it is set to the empty string? The record assumes
  that a value less than 1 stops the start (R5), and that the empty string counts as unset (R4). The other answer under
  consideration is that 0 turns the limit off. `@media-lead` decides. Affects R1, R4, and R5.
- **O3.** For a request without `Content-Length`, the service stops reading once the body passes the upload limit, so
  the size of the upload is unknown. Should the log record of R2 name the number of bytes read up to that point, or only
  state that the size exceeds the limit? The record assumes the second: R2 requires the size only where
  `Content-Length` declares it. `@media-lead` decides. Affects R2 and R3.
- **O4.** Does any program, such as a log alert or a dashboard query, match the text
  `file too large: got <n> MB, limit <m> MB`? If one does, the text is a published interface and R3 stays. If none
  does, R3 is removed and the wording belongs to the code. `@media-lead` and the platform team decide. Affects R3.
````

### Message to the user

I wrote `docs/adr/0001-upload-size-limit.md` and left it as `Proposed`. Open points O1 to O4 have to be closed before it can be accepted.

**Two items from the meeting notes are separate decisions.** I left both out of this record. Each one gets a record of its own if you want it:

- **`loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before exiting.** This covers every setting, not just the upload limit, and would change for different reasons. Proposed record: "Report every invalid setting in one error at start". R5 only requires that a bad `UPLOAD_MAX_MB` stops the start, and that is consistent with this second record.
- **Integration tests move from the in-memory fake to a MinIO container.** This decides how the service is tested, not how uploads are limited. Proposed record: "Run the integration tests against a MinIO container". Once that lands, the 413 test can confirm "no byte is stored" (R1) against a real S3 API.

Should I draft either record?

**The `int32` bound (2147483647) is not a rule here.** The bound comes from how `loadSettings` parses every integer setting. It was not chosen for this one. R5 refers to "the largest value an integer setting of `internal/config` can hold" and does not copy the number. Do you want me to add a page of limits, for example `docs/limits.md`, that records this bound?

**The two CI tests are not rules.** Each one is a check for another rule: the one-byte-over test checks R1 and the `UPLOAD_MAX_MB=abc` test checks R5. They're described in **Implementation notes**, and each gets an entry under **Confirmation** once it exists.

**Things I need from you:**

- What is the platform team's GitHub account or team handle for **Participants and approvers**?
- The notes give no reason for the default of 25 MB. Do you want a reason added to the Justification?
- The notes name no rejected alternatives. I added A1 (store the body, then delete it) and A2 (fall back to 25 on an invalid value) because R1 and R5 rule them out. Please confirm they match what was discussed, or tell me to remove them.
- The repository has no reading guide for its records. Without one, no change has to declare which rules it implements. Do you want me to add `docs/adr/README.md` with a guide? If so, every change to the code it covers would have to end its commit message and its pull request description with `Implements:` and `Defers:` trailers that name the rules.
