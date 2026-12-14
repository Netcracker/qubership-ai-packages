### File: docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` with HTTP 413 before storing it

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: approves R1 to R4.
- Platform team: approves R1 to R4.

## Context

`example/media-store` stores files that users upload over HTTP. `internal/upload` handles `POST /files` and writes
the request body to the object store. `internal/config` reads the service's settings from environment variables in
`loadSettings`. That function parses each integer setting with `strconv.ParseInt(value, 10, 32)` and stores it in an
`int32`.

Operators need to set the largest upload that an installation accepts. The service also needs a default for
installations that set nothing.

## Decision

We will refuse with HTTP 413 any upload to `POST /files` that is larger than a limit set in megabytes by
`UPLOAD_MAX_MB`, 25 MB by default, and store none of its body.

### Terms

- **upload**: one request to `POST /files`.
- **upload size**: the number of bytes in the body of an upload.
- **MB**: 1048576 bytes.
- **upload limit**: the largest upload size that the service accepts, as R1 sets it.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error,
  and `main` exits on that error.

### Rules

#### The limit

- **R1** (`internal/config`). The upload limit is the value of `UPLOAD_MAX_MB` in MB. Where `UPLOAD_MAX_MB` is unset,
  the upload limit is 25 MB.
- **R2** (`internal/config`). A value of `UPLOAD_MAX_MB` that is not a base-10 integer, that is less than 1, or that is
  larger than the largest value the setting holds stops the start, and the error names `UPLOAD_MAX_MB`.

#### Refusing an upload

- **R3** (`internal/upload`). When the upload size of an upload is larger than the upload limit, the service responds
  with HTTP 413 and writes no byte of the request body to the object store.
- **R4** (`internal/upload`). When the service refuses an upload under R3, it logs a record at `info` level with the
  text `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size in MB and `<m>` is the upload limit
  in MB.

### Implementation notes

Adds no requirement. Compute the limit in bytes as an `int64`: the largest `int32` value times 1048576 overflows an
`int32`. Where a request carries `Content-Length`, compare that value with the limit before opening a write to the
object store. Where it does not, read the body through `http.MaxBytesReader` with the limit and buffer it, or stage it
locally. Start the write to the object store only after the read ends within the limit, because an aborted multipart
upload can still leave parts in the store. Round `<n>` up in the log record so that an upload one byte over the limit
logs a value larger than `<m>`.

The tests the team plans for this record are an upload one byte over the upload limit that expects HTTP 413 (R3), and
a start with `UPLOAD_MAX_MB=abc` that expects the process to exit (R2). They join **Confirmation** when they land.

### Justification

A refusal before the write keeps an oversized body out of the object store, so the store holds no partial objects
that need cleanup (R3). A limit in a setting lets each installation choose its own, and the default of 25 MB gives
an installation that sets nothing a bound (R1). An invalid value stops the start, so an operator finds the mistake at
deploy time rather than through uploads refused, or accepted, against a limit they did not set (R2). A refusal is
caused by the client's input, not by a fault of the service, so its log record is at `info` level (R4).

### Alternatives considered

- **A1. Write the body to the object store, then check its size and delete the object when it is too large.** Rejected
  by R3: the service writes bytes of a refused upload, and a failed delete leaves them there.
- **A2. Fall back to 25 MB when `UPLOAD_MAX_MB` holds an invalid value.** Rejected by R2: the service would run with a
  limit the operator did not choose, and nothing would show the mistake.

## Consequences

Positive:

- A mistyped `UPLOAD_MAX_MB` shows up when the service is deployed, not later in production traffic (R2).

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 MB after the upgrade (R1).
- An installation whose environment holds an invalid `UPLOAD_MAX_MB` stops at start after the upgrade (R2).

## Open points

- **O1.** Does MB in `UPLOAD_MAX_MB` mean 1048576 bytes or 1000000 bytes? The record assumes 1048576. `@media-lead`
  decides. Affects R1, R3, and R4.
- **O2.** Is the upload size the whole request body, or only the file part of a `multipart/form-data` body? The record
  assumes the whole body. `@media-lead` decides. Affects R3 and R4.
- **O3.** Should a value of `UPLOAD_MAX_MB` below 1 stop the start? The record assumes it does. Other answers are that
  0 turns the limit off, or that values below 1 are accepted as they are. `@media-lead` decides. Affects R2.
- **O4.** Does any program, such as an alert or a dashboard query, match the text `file too large: got <n> MB, limit
  <m> MB`? If so, R4 keeps the text. If not, R4 requires only that the record states the upload size and the upload
  limit, and the code decides the wording. `@media-lead` decides. Affects R4.
- **O5.** What does `<n>` in R4 report for an upload without `Content-Length`, when the service stops reading once the
  body passes the limit? Possible answers are the bytes read up to the refusal, a marker such as `more than <m>`, or
  refusing every upload without `Content-Length`. `@media-lead` decides. Affects R3 and R4.
````

### Message to the user

I wrote ADR-0001 as `docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md`, the first record in the repository. It covers the upload limit and nothing else. Its status is `Proposed`. Although the platform team approves, open points O1 to O5 block acceptance, so the record can't become `Accepted` until each one has an answer.

**Two items from the meeting need records of their own.** Each is a separate decision that changes for a different reason, so I left both out of this record. Should I write them?

- `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before it exits. This applies to every setting, not only to `UPLOAD_MAX_MB`. R2 only requires that an invalid `UPLOAD_MAX_MB` stops the start and that the error names it, which fits that other decision.
- The integration tests in `test/integration` move from the in-memory fake to a MinIO container. This decides how the service is tested, not how uploads are limited.

**The two CI tests aren't rules.** Each one only tests a rule that's already in the record: the 413 test covers R3, and the `UPLOAD_MAX_MB=abc` test covers R2. For now they're listed under **Implementation notes**. Once they land, add them under **Confirmation** with their test names.

**The `int32` bound isn't in the record.** The value 2147483647 comes from the data type `loadSettings` happens to use, not from a decision, so R2 says "the largest value the setting holds" and doesn't copy the number. I suggest adding a page of limits, such as `docs/limits.md`, that lists `UPLOAD_MAX_MB` with its range.

**Questions for you:**

1. Which GitHub team or account approves for the platform team? I'll add it to **Participants and approvers**.
2. Do you want a reading guide in `docs/adr/README.md`? It would map the layers to paths, such as `internal/upload` and `internal/config`, so changes can be checked against the numbered rules. Adding it commits the team to a process: every commit message and pull request description that changes code under those paths has to end with `Implements:` and `Defers:` trailers naming the rules. Until a guide exists, the rules still apply, but no change owes the trailers.
