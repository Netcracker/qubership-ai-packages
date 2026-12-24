### File: docs/adr/0001-upload-size-limit.md

````markdown
# Refuse uploads larger than a configurable limit, 25 MB by default

## Status

Proposed

## Context

`media-store` stores files that users upload over HTTP. `internal/upload` handles `POST /files` and writes the files to
an object store. `internal/config` reads the settings of the service from environment variables.

## Decision

We will refuse an upload larger than a configurable limit before any of it is stored. The limit is 25 MB unless the
operator sets another value.

### Terms

- **MB**: 1048576 bytes.
- **upload size**: the number of bytes in the body of a `POST /files` request, after any transfer encoding is removed.
- **upload limit**: the largest upload size that the service accepts, as R3 and R4 set it.
- **stops the start**: the process exits before it serves a request. A function that reads settings meets a rule with
  this outcome by returning an error.

### Rules

#### Refusing an upload

- **R1** (`internal/upload`). When the upload size of a `POST /files` request is greater than the upload limit, the
  service responds with HTTP 413 and writes no part of the request body to the object store. An upload size equal to the
  upload limit is not refused under this rule.
- **R2** (`internal/upload`). When the service refuses a `POST /files` request because its upload size is greater than
  the upload limit, it writes a log record at `info` level. The record gives the upload limit and, where the request has
  a `Content-Length` header, the upload size.

#### Setting the limit

- **R3** (`internal/config`). The environment variable `UPLOAD_MAX_MB` sets the upload limit as a whole number of MB.
- **R4** (`internal/config`). When `UPLOAD_MAX_MB` is not set, the upload limit is 25 MB, including on an existing
  installation that upgrades.
- **R5** (`internal/config`). A value of `UPLOAD_MAX_MB` that is not a whole number, or that is greater than the largest
  value the setting can hold, stops the start with an error that names `UPLOAD_MAX_MB`.

### Implementation notes

Adds no requirement.

- Compare `Content-Length` with the upload limit first, so that a request that declares a larger body is refused without
  reading it. For a request with no `Content-Length`, read the body through a reader that stops at the upload limit,
  such as `http.MaxBytesReader`, and start writing to the object store only after the whole body has been read.
- Convert the setting to bytes in `int64`. The product overflows `int32` from 2048 MB upward.
- Useful test cases are an upload one byte over the upload limit, which exercises R1, and a start with
  `UPLOAD_MAX_MB=abc`, which exercises R5.

## Consequences

Negative:

- After an upgrade, a client whose uploads of more than 25 MB used to succeed gets HTTP 413 unless the operator sets
  `UPLOAD_MAX_MB` (R1, R4). In return, every installation has a bound on the size of one upload without configuring it.
- The service has to hold the whole body of an upload with no `Content-Length` before it writes to the object store,
  because the upload size is unknown until then (R1). This uses memory or temporary disk space up to the upload limit
  for each such request, and it keeps partial files out of the object store.

## Open points

- **O1.** Is 1 MB 1048576 bytes or 1000000 bytes? The record assumes 1048576. The platform team decides. Affects R1, R2,
  R3, and R4.
- **O2.** Does the upload limit apply to the whole request body or only to the content of the file? The record assumes
  the request body. The two differ if clients send `multipart/form-data`, where the body also holds boundaries and part
  headers. The platform team decides. Affects R1 and R2.
- **O3.** What does the log record give as the upload size when the request has no `Content-Length`? The record assumes
  that it gives only the upload limit. The alternatives are to give the number of bytes read before the refusal, or to
  read the rest of the body to count it. The platform team decides. Affects R2.
````

### Message to the user

I drafted `docs/adr/0001-upload-size-limit.md`, which covers the upload limit only. It stays `Proposed`, although the platform team approves the decision, because ADR-0001 O1, ADR-0001 O2, and ADR-0001 O3 have to be settled first.

**Questions that block acceptance**

1. Is 1 MB 1048576 bytes or 1000000 bytes? I assumed 1048576 (ADR-0001 O1).
2. Does the limit apply to the whole request body or only to the file content? I assumed the request body (ADR-0001 O2). If clients send `multipart/form-data`, a file of exactly the limit would then be refused.
3. What should the log give as the size when a request has no `Content-Length`? I assumed only the limit (ADR-0001 O3).

**Two decisions I propose to record separately**

Each would change for its own reasons. Should I write either record?

- **Report every invalid setting in one error at start**: `loadSettings` collects the invalid settings, and `main` logs the error at `error` level before it exits. This applies to all settings.
- **Run the integration tests against a MinIO container**: this replaces the in-memory fake for all the integration tests.

**What I left out of the rules**

- **The exact log text.** ADR-0001 R2 fixes the level and the information in the record, and the wording belongs in the code. Will a program, such as an alert, match `file too large: got <n> MB, limit <m> MB`? If so, the text becomes an interface and I will add it. In whole megabytes, a file one byte over the limit could be logged as `got 25 MB, limit 25 MB`, so I suggest logging bytes.
- **The maximum of 2147483647.** It comes from the `int32` type and the 32-bit `strconv.ParseInt` call, and nobody chose it as a limit. ADR-0001 R5 still makes a larger value stop the service at start. I suggest documenting the number on a page of limits, such as `docs/limits.md`.
- **The two CI tests as requirements.** They check ADR-0001 R1 and ADR-0001 R5, so I listed them as test cases in the implementation notes. Once they exist, add them under a **Confirmation** heading.
- **The owner and the approver.** The repository has no convention that asks for these fields. If you want them, I will add `@media-lead` as the owner and the platform team as the approver.

**Other questions**

- Why is the limit needed, and why 25 MB? The notes give no reason, so the record has no **Justification**.
- Did you consider alternatives, such as enforcing the limit in a reverse proxy? The notes mention none, so the record lists none.
- Should `UPLOAD_MAX_MB=0` or a negative value stop the service at start? As written, `0` refuses every non-empty upload, and a negative value refuses every upload. An operator might expect `0` to mean "no limit".
- Do you want a `docs/adr/README.md` that explains how to check changes against the records? It would commit the team to ending each commit message and pull request description for governed code with `Implements:` and `Defers:` trailers wherever the change brings or postpones a rule. I have not added one.
