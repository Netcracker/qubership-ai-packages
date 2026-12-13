### File: docs/adr/0001-refuse-uploads-over-size-limit.md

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

`example/media-store` stores files that users upload over HTTP. `internal/upload` handles `POST /files` and writes the
uploaded file to the object store. `internal/config` reads the service's settings from environment variables in
`loadSettings`. That function parses each integer setting with `strconv.ParseInt(value, 10, 32)` and stores the result in
an `int32`.

## Decision

We will refuse a `POST /files` request whose body is larger than the limit that `UPLOAD_MAX_MB` sets in megabytes. The
service responds with HTTP 413 and stores none of the body, and an invalid `UPLOAD_MAX_MB` value stops the start.

### Terms

- **megabyte (MB)**: 1000000 bytes.
- **upload size**: the number of bytes in the body of a `POST /files` request.
- **upload limit**: the number of bytes that R3 sets.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets a rule that requires this by
  returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When a `POST /files` request has an upload size larger than the upload limit, the upload handler
  responds with HTTP 413 and writes no byte of the request body to the object store.
- **R2** (`upload`). When the upload handler refuses a `POST /files` request under R1, it logs
  `file too large: got <n> MB, limit <m> MB` at `info` level. `<n>` is the upload size in megabytes, and `<m>` is the
  value of `UPLOAD_MAX_MB`.

#### The `UPLOAD_MAX_MB` setting

- **R3** (`config`). The upload limit is the value of `UPLOAD_MAX_MB` in megabytes. Where the environment does not set
  `UPLOAD_MAX_MB`, the upload limit is 25 megabytes.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not a base-10 integer stops the start. This includes the empty
  string. A value that the integer type of the setting cannot hold also stops the start.

### Implementation notes

Adds no requirement. Compute the upload limit in bytes as an `int64`. The largest value that an `int32` setting holds,
multiplied by 1000000, does not fit in an `int32`.

Where the request carries a `Content-Length` larger than the upload limit, refuse it before reading the body. Where it
does not, wrap the body in `http.MaxBytesReader` with the upload limit. Read the body up to the limit before writing
anything to the object store, either into memory or into a temporary file. A body streamed straight to the object
store has written part of itself by the time the reader reports the limit.

Two tests cover the rules. An integration test uploads a file one byte larger than the upload limit, and expects 413
and no new object in the store. A test starts the service with `UPLOAD_MAX_MB=abc` and expects the process to exit
before it serves a request.

### Justification

A body that the service refuses before storing takes no space in the object store, and no cleanup job has to find and
delete it (R1). A refused upload comes from the client's input and is not a fault of the service, so its log record goes
to `info` and not to `error` (R2). A setting with a default lets an operator change the limit without a release (R3). An
invalid value that stops the start shows the misconfiguration at deploy time. A service that started with a default or
a truncated value would have a limit that nobody chose (R4).

### Alternatives considered

- **A1. Store the body, then delete the object when it turns out to be larger than the limit.** Rejected by R1: the
  object store receives bytes of a refused upload, and a failed delete leaves them there.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 MB (25000000 bytes) with HTTP
  413 (R3). A client that uploaded larger files before this change gets 413 after the upgrade.
- When a request has no `Content-Length`, the service has to read the body up to the upload limit before it writes any
  of it (R1). The service then holds up to one upload limit per such request in memory or on disk.

## Open points

- **O1.** Does a megabyte mean 1000000 bytes or 1048576 bytes? The record assumes 1000000 bytes. `@media-lead` decides.
  This affects R1, R2, and R3 through the term **megabyte**.
- **O2.** Does the upload size count the whole request body, or only the file part of a multipart body? The record
  assumes the whole request body. `@media-lead` decides. This affects R1 and R2 through the term **upload size**.
- **O3.** Does an alert or a log query match the text that R2 sets? If one does, R2 keeps the exact text. If none does,
  R2 only requires that the log record names the upload size and the upload limit, and the wording belongs in the code.
  `@media-lead` decides, together with whoever owns the service's alerts. This affects R2.
- **O4.** Does an empty `UPLOAD_MAX_MB` stop the start, or does it count as unset and give the default of 25 MB? The
  record assumes that it stops the start. `@media-lead` decides. This affects R3 and R4.
````

### Message to the user

I wrote ADR-0001 at `docs/adr/0001-refuse-uploads-over-size-limit.md`. The repository has no records yet, so it uses the default location and the full template. Its status is `Proposed`, and open points O1 to O4 block acceptance until they're answered.

**Two decisions from the meeting are not in this record.** Each one has a different reason to change from the upload limit, so each belongs in its own record. Should I write them?

1. **Reporting invalid settings.** `loadSettings` collects every invalid setting into one error, and `main` logs that error at `error` level before it exits. This applies to every setting, not just `UPLOAD_MAX_MB`.
2. **Running the integration tests against MinIO.** The tests in `test/integration` would use a MinIO container instead of the in-memory fake. This is a decision about how the system is tested.

**Changes from the meeting notes:**

- **The int32 range.** The rules don't mention `int32` or 2147483647, because those numbers describe the current code rather than a decision. R4 says instead that a value the setting's integer type cannot hold stops the start.
- **The two CI tests.** They don't get rules of their own because each one only tests R1 or R4. I described them under Implementation notes. Once they land, they should be added under a **Confirmation** section.

**Please check:**

- **My reasoning.** The meeting notes give no reasons, so I wrote the Justification and alternative A1 myself. Please confirm them or replace them with the team's reasons.
- **Platform team.** What GitHub handle should go under **Participants and approvers**?
- **Zero or negative limits.** No rule covers `UPLOAD_MAX_MB=0` or a negative value. Right now the implementer decides, and either value would refuse every upload. Should such a value stop the start?
- **The log text in R2.** `<n>` in whole megabytes prints `got 25 MB, limit 25 MB` for an upload one byte over a 25 MB limit. When a request has no `Content-Length`, the handler stops reading at the limit, so it doesn't know the real size. If O3 keeps the exact text, decide how `<n>` is rounded and what it shows when the size is unknown.
- **A reading guide.** I didn't add one. With a guide in `docs/adr/README.md`, every change to code the records govern has to end its commit message and pull request description with `Implements:` and `Defers:` trailers. Do you want one?
