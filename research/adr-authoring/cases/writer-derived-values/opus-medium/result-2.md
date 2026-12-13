### File: docs/adr/0001-refuse-uploads-over-the-size-limit.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` megabytes with HTTP 413 before storing it

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: approves R1 to R4.
- Platform team: approves R1 to R4.

## Context

example/media-store is a Go service that stores the files users upload over HTTP. `internal/upload` handles
`POST /files` and writes each file to the object store. `internal/config` reads the service's settings from environment
variables in `loadSettings`. It parses each integer setting with `strconv.ParseInt(value, 10, 32)` and stores it in an
`int32`.

HTTP defines status 413 (Content Too Large, RFC 9110, section 15.5.14) for a request whose content is larger than the
server is willing to process.

## Decision

We will refuse every upload larger than a limit that `UPLOAD_MAX_MB` sets in megabytes, with HTTP 413 and before its
body is stored.

### Terms

- **upload**: a `POST /files` request.
- **upload size**: the number of bytes in the body of an upload.
- **megabyte**: `<bytes per megabyte>` bytes.
- **upload limit**: the number of bytes that R3 sets.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets a rule that uses this term
  by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When the upload size of an upload exceeds the upload limit, the service responds with HTTP status
  413, and the object store holds no object for that upload.
- **R2** (`upload`). When the service refuses an upload under R1, it writes one log record at `info` level with the text
  `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size in megabytes and `<m>` is the value of
  `UPLOAD_MAX_MB`.

#### The limit setting

- **R3** (`config`). The environment variable `UPLOAD_MAX_MB` sets the upload limit in megabytes. Where the variable is
  unset, the upload limit is 25 megabytes.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not an integer, or that the type of the setting cannot hold,
  stops the start.

### Implementation notes

Adds no requirement. Where an upload declares a `Content-Length` larger than the upload limit, refuse it before reading
the body. Otherwise, read the body through `http.MaxBytesReader` set to the upload limit, and map the
`*http.MaxBytesError` it returns to 413. Where the body is streamed to the object store, abort the multipart upload, so
that no object remains for the refused upload. Read `UPLOAD_MAX_MB` in `loadSettings` the way the other integer
settings are read.

Two tests are recommended for CI. The first uploads a body one byte larger than the upload limit, and expects 413 and no
stored object (R1). The second starts the service with `UPLOAD_MAX_MB=abc` and expects the start to stop (R4). Each one
joins **Confirmation** once it lands.

### Justification

Status 413 is the status HTTP defines for this case, so clients and proxies recognize the refusal without knowing this
service (R1). Refusing before the body is stored keeps bytes that the service refuses out of the object store (R1). An
environment variable lets each deployment pick its limit without a new release (R3). An invalid value that stops the
start shows a typo at deploy time, where a fallback would leave a deployment running with a limit nobody set (R4). An
`info` record makes each refusal visible in the logs without reporting a client's oversized upload as a fault of the
service (R2).

### Alternatives considered

- **A1. Fall back to the default of 25 when `UPLOAD_MAX_MB` is invalid.** Rejected by R4: a typo in the value would
  set the limit silently.
- **A2. Store the body, then delete the object once it turns out larger than the limit.** Rejected by R1: the object
  exists in the object store until the delete runs, and stays there when the delete fails.

## Consequences

Positive:

- A misconfigured `UPLOAD_MAX_MB` shows when a deployment starts, not when the first upload is refused or accepted
  (R4).

Negative:

- An installation that leaves `UPLOAD_MAX_MB` unset refuses uploads larger than 25 megabytes after the upgrade (R3).
  A client that uploads larger files gets 413 until the installation raises the limit.

## Open points

- **O1.** How many bytes is a megabyte: 1000000 or 1048576? `@media-lead` decides. It affects the term **megabyte**,
  and with it R1, R2, and R3.
- **O2.** The term **upload size** assumes that the limit applies to the whole request body of `POST /files`. The
  alternative is that it applies to the file part of a multipart body only. `@media-lead` decides. It affects R1 and
  R2.
- **O3.** Does an alert or a log query match the text `file too large: got <n> MB, limit <m> MB`? If one does, R2
  keeps the text. If none does, R2 becomes "the record names the upload size and the upload limit", and the wording
  moves to the code. `@media-lead` decides, with the platform team. It affects R2.
````

### Message to the user

I wrote `docs/adr/0001-refuse-uploads-over-the-size-limit.md` with the status `Proposed`. The platform team has approved it, but it can't become `Accepted` until open points O1 to O3 are settled: how many bytes a megabyte is, whether the limit covers the whole request body or only the file part, and whether any alert or log query matches the log text.

Some items from the meeting notes are not in this record:

- **Collecting every invalid setting in one error, and `main` logging it at `error` level.** These apply to every setting the service reads, not only to `UPLOAD_MAX_MB`. That makes them a separate decision with a separate reason to change. I propose a record of its own, such as "Report every invalid setting in one start error". R4 doesn't depend on it.
- **Moving the integration tests from the in-memory fake to a MinIO container.** This decides how the service is tested, not how uploads are limited. I propose a separate record for it too. I can draft both records if you want them.
- **The maximum value 2147483647.** This only describes the `int32` that `loadSettings` uses today. R4 states the decision itself: a value the setting's type can't hold stops the start. That way, a change of type doesn't make the record wrong.
- **The two CI tests.** A test of a rule isn't a rule of its own. I recommended both tests under **Implementation notes**, and each one goes under **Confirmation** once it lands.

The notes didn't list any alternatives. I added A1 (fall back to the default when the value is invalid) and A2 (store the body, then delete it), because they show what R4 and R1 rule out. Please confirm the team agrees with them.

Questions:

1. What is the platform team's GitHub handle for **Participants and approvers**?
2. Why is the default 25 MB? The Justification gives no reason for that value yet.
3. Does the service enforce any upload limit today? If it doesn't, the Negative consequence is a real behavior change, and the change's release notes should mention it.
4. Should a value of `UPLOAD_MAX_MB` that is zero or negative also stop the start? As written, R4 only covers values that aren't integers or don't fit the type, so how to handle zero or a negative value is left to the implementer.
5. Do you want a reading guide in `docs/adr/README.md`? It would map the layer names `upload` and `config` to their paths. It would also commit the team to ending every commit message and pull request description that touches those paths with `Implements:` and `Defers:` trailers that name the rules. Without the guide, the records still bind changes, but no change owes the trailers.
