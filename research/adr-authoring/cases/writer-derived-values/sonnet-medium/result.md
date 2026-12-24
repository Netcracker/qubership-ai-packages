### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse uploads larger than a configurable limit

## Status

Proposed

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`, and `internal/config`
reads the settings from environment variables.

## Decision

We will refuse an upload that is larger than a limit, before the service stores it. The operator sets the limit in
megabytes with `UPLOAD_MAX_MB`.

### Terms

- **upload size**: the number of bytes of the file sent in a `POST /files` request, without HTTP headers or multipart
  framing (see O2).
- **upload limit**: the largest upload size that the service accepts.
- **stops the start**: the process exits before it serves a request. A settings parser meets this by returning an
  error.

### Rules

#### Setting

- **R1** (`config`). The upload limit is `UPLOAD_MAX_MB` megabytes of `<bytes per MB>` bytes each. When
  `UPLOAD_MAX_MB` is unset, the upload limit is 25 MB.
- **R2** (`config`). An `UPLOAD_MAX_MB` value that is not a decimal integer, or that is larger than the largest value
  the setting can hold, stops the start.

#### Refusal

- **R3** (`upload`). The service refuses a `POST /files` request whose upload size is larger than the upload limit with
  HTTP 413, and stores no part of the file.
- **R4** (`upload`). When the service refuses an upload because its upload size is larger than the upload limit, it
  logs `file too large: got <n> MB, limit <m> MB` at `info` level, where `<n>` is the upload size and `<m>` is the
  upload limit.

### Implementation notes

Adds no requirement.

- Compute the upload limit in bytes as an `int64`. The product overflows an `int32` for large values of
  `UPLOAD_MAX_MB`.
- Enforce the limit while reading the file, and do not rely only on the `Content-Length` header. A request can omit the
  header, and in a multipart request it counts more than the file.
- Round `<n>` up in the log message, so that a file one byte over a 25 MB limit is not reported as
  `got 25 MB, limit 25 MB`.
- Add two tests to CI: one uploads a file one byte over the upload limit and expects 413, and one starts the service
  with `UPLOAD_MAX_MB=abc` and expects the process to exit.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` gets a 25 MB limit on upgrade, so a larger upload is refused with
  HTTP 413 (R1, R3).

## Open points

- **O1.** How many bytes is one megabyte in `UPLOAD_MAX_MB`: 1000000 or 1048576? `@media-lead` decides. Affects R1,
  R3, and R4.
- **O2.** Does the upload limit apply to the file alone, as the definition of **upload size** assumes, or to the whole
  request body? `@media-lead` decides. Affects R3 and R4.
- **O3.** Does any program, such as an alert or a log-based metric, match the text of the log message in R4? If one
  does, the exact text stays in R4. If none does, R4 requires only that the record gives the upload size and the upload
  limit. `@media-lead` decides. Affects R4.
````

### Message to the user

I wrote ADR-0001 as `Proposed`. The platform team's approval is in your notes, but three open points block `Accepted`. Please answer these, or pass them to `@media-lead`:

1. **Megabyte (ADR-0001 O1):** is it 1000000 or 1048576 bytes? The "one byte over" test depends on the answer.
2. **What is measured (ADR-0001 O2):** the file alone, or the whole request body? I assumed the file.
3. **Log text (ADR-0001 O3):** does any alert or metric match `file too large: …`? If not, the wording belongs in the code rather than in the rule.

Once they are settled, the status can change to `Accepted` with that day's date.

**Two decisions I left out.** Each has its own reason to change, so I suggest a separate record for each. Should I write them?

- **Report all invalid settings at once:** `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before it exits. This applies to every setting, not only the upload limit.
- **Run integration tests against MinIO:** the tests in `test/integration` move from the in-memory fake to a MinIO container, so that they exercise a real S3 API. This is a testing decision that stands without an upload limit.

**Other changes from the notes:**

- **CI tests:** they are in the implementation notes, not the rules, because they only test ADR-0001 R2 and ADR-0001 R3. List them under a Confirmation heading once they exist.
- **The `int32` maximum:** ADR-0001 R2 does not copy 2147483647, because the bound comes from the data type. I suggest recording it, with its type, on a page of the service's limits.
- **Owner and approvers:** the repository has no records or guide that ask for these fields, so I left them out. I can add `@media-lead` as owner and the platform team as approver if you want them.
- **Zero and negative values:** the notes don't cover them. I added no rule, on the assumption that a limit that refuses uploads would be noticed quickly.

**Optional reading guide:** I can also add a `docs/adr/README.md` so that changes are checked against these rules. It would commit the team to ending every commit message and pull request description for governed code with `Implements:` and `Defers:` trailers naming the rules. Do you want that?
