### File: docs/adr/0001-refuse-uploads-over-the-upload-max-mb-limit.md

````markdown
# Refuse uploads larger than the limit that `UPLOAD_MAX_MB` sets, with HTTP 413

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves R1 to R4.

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`. `internal/config` reads
the settings from environment variables in `loadSettings`. It parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`, so the largest value it accepts for an integer setting is
2147483647.

## Decision

We will refuse an upload that is larger than a limit with HTTP 413 before its body is stored. The operator sets the limit
in MB with `UPLOAD_MAX_MB`, and the service stops the start where that value is invalid.

### Terms

- **upload**: a request to `POST /files`.
- **upload size**: the number of bytes of the file that an upload carries. O2 asks whether this excludes the framing of
  the request.
- **MB**: `<bytes per MB>` bytes. O1 asks for the value.
- **limit**: the number of MB that R1 gives, converted to bytes.
- **maximum of an integer setting**: the largest whole number that `loadSettings` accepts for an integer setting. Context
  gives it.
- **stops the start**: the process exits before it serves a request. A parser meets this by returning an error.

### Rules

#### The limit

- **R1** (`config`). The limit is the value of the environment variable `UPLOAD_MAX_MB` in MB, and 25 MB where
  `UPLOAD_MAX_MB` is not set.
- **R2** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal whole number, that is below 1, or that is above
  the maximum of an integer setting stops the start. O3 asks whether the value 0 and negative values belong here.

#### Refusing an upload

- **R3** (`upload`). Where the upload size of an upload is larger than the limit, the service refuses the upload with
  HTTP status 413 and stores none of its body in the object store.
- **R4** (`upload`). Where the service refuses an upload because its upload size is larger than the limit, it writes a
  log record at `info` level that gives the upload size and the limit, both in MB.

### Implementation notes

Adds no requirement. Convert the limit to bytes in 64-bit arithmetic, because the largest value of `UPLOAD_MAX_MB`
overflows 32 bits once it is multiplied into bytes. Check the declared content length first, and cap the bytes read from
the body as well, such as with `http.MaxBytesReader`, so that an upload without a declared length is refused too.

Add two integration tests under `test/integration` and run them in CI:

- A test that uploads a file one byte over the limit and expects 413.
- A test that starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop.

### Justification

Refusing before the body is stored keeps oversized files out of the object store (R3). Stopping the start on an invalid
value shows a misconfiguration at deploy time and never applies a limit the operator did not choose (R2). The default
gives an installation that sets nothing a bounded upload size (R1).

### Alternatives considered

- **A1. Fall back to 25 MB where `UPLOAD_MAX_MB` is invalid.** Rejected by R2: the service would run with a limit the
  operator did not set.
- **A2. Store the body, compare its size afterward, and delete it where it is too large.** Rejected by R3: an oversized
  body would reach the object store.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses uploads over 25 MB after the upgrade (R1, R3).
- An installation whose `UPLOAD_MAX_MB` is invalid no longer starts (R2).

## Open points

- **O1.** How many bytes is one MB: 1000000 or 1048576? The platform team decides. It affects the term **MB**, and
  through it R1, R3, and R4.
- **O2.** Is the upload size the number of bytes of the file only, or of the whole request body, including multipart
  framing? The platform team decides. It affects R3 and R4.
- **O3.** The record assumes that R2 also stops the start for the values 0 and below, although an `int32` accepts them.
  Should 0 or a negative value stop the start, or should one of them mean "no limit"? The platform team decides. It
  affects R2.
````

### Message to the user

I wrote one record, `docs/adr/0001-refuse-uploads-over-the-upload-max-mb-limit.md`, with the status `Proposed`. It has three open points (O1 to O3), so the status stays `Proposed` and there is no Date heading yet.

I did not write these parts of the notes into the record:

- **Two more decisions.** I suggest a record for each:
  - `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level. This covers every setting, not only the upload limit.
  - The integration tests move from the in-memory fake to a MinIO container. This is a test dependency.

  Tell me if you want either one written.
- **The two CI tests.** They are in **Implementation notes**. **Confirmation** has no entries yet, and each test joins it when it lands.
- **The log text.** R4 requires an `info` record with the size and the limit, and it leaves out the wording `file too large: got <n> MB, limit <m> MB`. Does an alert, a dashboard, or a log parser match that text? If one does, I will put the text into R4. Also, whole-MB rounding can print `got 25 MB, limit 25 MB` for a file one byte over. Is that acceptable?
- **The number 2147483647.** It comes from the `int32` type, so no rule states it. Context states it, and R2 refers to it as "the maximum of an integer setting". I suggest a page of limits, such as `docs/limits.md`, that states it, and I can write that page.

Questions:

1. How many bytes is one MB, 1000000 or 1048576 (O1)? The term **MB** holds the placeholder `<bytes per MB>` until you answer.
2. Does the upload size mean the file only, or the whole request body (O2)?
3. Should 0 or a negative `UPLOAD_MAX_MB` stop the start (O3)? The notes say nothing about it.
4. What is the GitHub account of the platform team's approver? I wrote the team without an account.
5. Did the service have an upload limit before this change? **Consequences** assumes that it did not.
6. Do you want a reading guide in `docs/adr/README.md`? The guide would commit the team to ending every commit message and pull request description with the `Implements` and `Defers` trailers for code under the mapped paths. It would need a short paragraph in `AGENTS.md`. I added neither.

I inferred **Justification**, **Alternatives considered**, and the **Negative** items from the notes. Please check them.
