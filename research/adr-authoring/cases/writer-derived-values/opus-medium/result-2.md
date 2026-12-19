### File: docs/adr/0001-limit-the-size-of-an-upload.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` megabytes with HTTP 413

## Status

Proposed

## Context

The service stores files that users upload with `POST /files`. The `upload` component (`internal/upload`) handles that
endpoint and writes each file to the object store. The `config` component (`internal/config`) reads the service's
settings from environment variables in `loadSettings`. That function parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`.

HTTP defines status 413 (Content Too Large) for a request whose content is larger than the server is willing or able to
process ([RFC 9110, section 15.5.14](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.14)).

## Decision

We will refuse an upload whose size is larger than a limit that `UPLOAD_MAX_MB` sets in megabytes, with HTTP 413 and
before an object is created for it. The limit defaults to 25 MB.

### Terms

- **upload**: a `POST /files` request.
- **size of an upload**: the number of bytes in the request body of the upload, without any transfer coding.
- **MB**: 1000000 bytes.
- **limit**: the size in MB that R3 sets.
- **stops the start**: the process exits with a non-zero status before it accepts a connection. `loadSettings` meets
  this by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When the size of an upload is larger than the limit, the service responds with HTTP status 413,
  and no object for that upload exists in the object store after the response.
- **R2** (`upload`). When the service refuses an upload under R1, it writes a log record at `info` level that names the
  limit and, where the upload has a `Content-Length` header, the size that header declares.

#### The setting

- **R3** (`config`). The environment variable `UPLOAD_MAX_MB` sets the limit in MB. When `UPLOAD_MAX_MB` is unset, the
  limit is 25 MB.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not a base-10 integer, that is less than 1, or that is larger
  than the largest value an integer setting holds stops the start. The error names `UPLOAD_MAX_MB`.

### Implementation notes

Adds no requirement. Compute the limit in bytes as an `int64`: 2147483647 MB in bytes does not fit in an `int32`. Use
`os.LookupEnv` to tell an unset `UPLOAD_MAX_MB` from an empty one, which is not an integer.

Where the upload has a `Content-Length` header larger than the limit, respond before reading the body. Otherwise, read
the body through `http.MaxBytesReader` with the limit in bytes. It returns an `*http.MaxBytesError` once the body passes
the limit, and the handler then responds with 413. A body that the handler streams to the object store has to be
aborted, not completed, at that point. An S3 multipart upload, for example, is aborted rather than completed.

The tests the meeting agreed on fit here: one test uploads a file one byte larger than the limit and expects 413 (R1),
and another starts the service with `UPLOAD_MAX_MB=abc` and expects it to exit (R4). Name them under **Confirmation**
once they exist.

### Justification

The meeting notes record the decision without its reasons. The reasons in this section are the author's reading, for the
approvers to confirm or correct.

Clients and proxies already handle 413, because HTTP defines it for this case (R1). When the service refuses an upload
before an object exists, no cleanup job has to find and delete oversized files (R1). A refused upload is a client
error that the service handles, so `info` is the right level. A record that names the size and the limit lets an
operator tell a user who hit the limit from a limit that is set too low (R2). When an invalid value stops the start,
the misconfiguration shows up at deploy time. A fallback to the default would show it only when uploads are refused
(R4). The notes give no reason for the default of 25 MB (R3).

### Alternatives considered

The meeting notes record no alternative.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 MB (R3). An operator who needs
  larger files has to set the variable before upgrading.
- An upload without a `Content-Length` header is read up to the limit before the service can refuse it (R1). The service
  spends that bandwidth and time on a request it then refuses.

## Open points

- **O1.** Is an MB 1000000 bytes, as this record assumes, or 1048576 bytes (a MiB)? The owner of the upload service
  decides. This affects R1, R3, and the definition of **MB**.
- **O2.** What should the log record of R2 name for an upload without a `Content-Length` header, whose size the service
  doesn't know when it refuses the upload? The options are the number of bytes read before the refusal, or only the
  limit, which is what R2 requires today. The owner of the upload service decides. This affects R2.
- **O3.** R4 assumes that a value of 0 or a negative value stops the start. The other options are that 0 turns the
  limit off, or that such a value is accepted and refuses every upload. The owner of the upload service decides. This
  affects R4.
````

### Message to the user

I wrote `docs/adr/0001-limit-the-size-of-an-upload.md` with the status `Proposed`. It can't be accepted until open points O1 (MB or MiB), O2 (what the log record names when there's no `Content-Length`), and O3 (what happens with 0 or a negative value) are answered.

Some things in the notes are not in this record:

- **Two separate decisions.** Two items in the notes aren't about the upload limit. First, `loadSettings` collecting every invalid setting into one error, which `main` logs at `error` level. That applies to every setting. Second, moving the integration tests from the in-memory fake to a MinIO container. Each of these changes for its own reason, so I'd give each its own record, such as `0002-report-every-invalid-setting-at-start.md` and `0003-run-integration-tests-against-minio.md`. Do you want me to write them?
- **The log message text.** R2 requires a log record at `info` that names the limit and the size. It doesn't fix the wording `file too large: got <n> MB, limit <m> MB`, because the code owns the wording of a message that only people read. Does any alert, dashboard, or log query match that text? If one does, the text is an interface other tools depend on, and I'll add it to R2.
- **The CI tests.** A test only checks a rule, so it isn't a rule itself. The two tests are in **Implementation notes**. Once they land, they go under **Confirmation** for R1 and R4.
- **The 2147483647 limit.** That number comes from `loadSettings` storing every integer setting in an `int32`, so R4 refers to "the largest value an integer setting holds" and doesn't copy it. I suggest a limits page, such as `docs/limits.md`, that says integer settings hold up to 2147483647 because `loadSettings` parses them into `int32`.
- **Owner and approvers.** The repository has no records yet, and nothing in it asks for **Owner** or **Participants and approvers** fields, so I left them out. Put `@media-lead` as owner and the platform team's approval in the pull request description. If you want these fields in every record, the repository needs a guide that asks for them.
- **Reasons and alternatives.** The notes don't say why the default is 25 MB or which other designs the meeting considered. I marked the Justification as my own reading. Can you send the real reasons and any rejected alternatives?
- **A reading guide.** I didn't add `docs/adr/README.md`. Adding one would commit the team to ending every commit message and pull request description that touches mapped code with `Implements:` and `Defers:` trailers. Do you want that guide?
