### File: docs/adr/0001-upload-size-limit.md

````markdown
# Refuse uploads larger than a configurable limit with HTTP 413

## Status

Proposed

## Context

The service stores files that users upload through `POST /files`. It reads its settings from environment variables at
start.

## Decision

We will refuse an upload larger than the limit with HTTP 413 before storing any of it, and we will let operators set the
limit with `UPLOAD_MAX_MB`.

### Terms

- **upload size**: the number of bytes in the file that a `POST /files` request carries. It excludes the request headers
  and any multipart framing around the file.
- **limit**: the upload size that R2 and R3 set.
- **stops the start**: the process exits before it serves a request. Code below the entry point meets this by returning
  an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When the upload size of a `POST /files` request is larger than the limit, the upload handler
  responds with HTTP 413 and writes no part of the file to the object store.

#### Setting the limit

- **R2** (`config`, `upload`). `UPLOAD_MAX_MB` sets the limit as a whole number of megabytes, where a megabyte is
  1000000 bytes.
- **R3** (`config`). When `UPLOAD_MAX_MB` is not set, the limit is 25 megabytes, including on an existing installation
  that upgrades.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not a whole number, or that is outside the range that the
  setting can hold, stops the start.

#### Logging a refusal

- **R5** (`upload`). When the upload handler refuses an upload because of the limit, it writes a log record at `info`
  level that gives the limit and the upload size. If the handler refuses the upload before it knows the upload size, the
  record gives the number of bytes of the file read so far instead.

### Implementation notes

Adds no requirement.

- Convert the setting to `int64` before multiplying it by the number of bytes in a megabyte. The product overflows an
  `int32` even for moderate limits.
- Count the bytes of the file while reading it, because a request can omit `Content-Length`. In a multipart request,
  `Content-Length` also covers the framing, so it can exceed the limit when the file does not.
- Useful test cases are a file one byte over the limit, which gets HTTP 413, and a start with `UPLOAD_MAX_MB=abc`, which
  stops.

## Consequences

Negative:

- After an upgrade, an installation that does not set `UPLOAD_MAX_MB` refuses files over 25 megabytes, including files
  of a size it accepted before (R3). Its operator has to raise the limit to keep accepting them.
- When a request does not declare the size of its file, the service has to hold the file in memory or on disk until it
  knows that the file is within the limit (R1). In return, the object store never receives part of a refused file.

## Open points

- **O1.** Is a megabyte 1000000 bytes or 1048576 bytes? R2 assumes 1000000. The platform team decides. The answer
  affects R2 and R3.
- **O2.** Which size does the log record give when the handler refuses an upload before it knows the upload size? R5
  assumes the number of bytes read so far. The alternative is to give only the limit and state that the size is unknown.
  The platform team decides. The answer affects R5.
````

### Message to the user

I drafted `docs/adr/0001-upload-size-limit.md`, the first record in the repository. It covers the upload limit only. Its status is `Proposed` despite the platform team's approval, because two open points block acceptance.

**Questions that block acceptance**

1. Is a megabyte 1000000 or 1048576 bytes? The notes don't say, and the "one byte over the limit" test depends on it. I assumed 1000000 (ADR-0001 O1, ADR-0001 R2).
2. What should the log give as the size when the service refuses a file before reading all of it? I assumed the number of bytes read so far (ADR-0001 O2, ADR-0001 R5).

**Other questions**

3. Why is the limit needed, and did the meeting weigh other options, such as a limit at a proxy? The notes give no reason, so the record has no Justification or Alternatives considered.
4. Should `UPLOAD_MAX_MB=0` or a negative value stop the service? The notes don't exclude them, so ADR-0001 R4 accepts them, and the service would then refuse every non-empty file.

**Two decisions that need their own records**

- **Reporting invalid settings:** `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level. This applies to all settings, not just the upload limit.
- **Integration tests on MinIO:** replacing the in-memory fake with a MinIO container is a decision about how the whole service is tested.

Do you want me to draft these two?

**What I left out of the rules**

- **The maximum of 2147483647:** it comes from the `int32` type, not from a choice about uploads. ADR-0001 R4 still makes a larger value stop the service. I suggest documenting the number on a page of limits, such as `docs/limits.md`, with `int32` as the reason.
- **The exact log text:** the wording `file too large: got <n> MB, limit <m> MB` belongs in the code. ADR-0001 R5 fixes the level and the information logged. If an alert or a script will match this text, tell me and I'll make it a rule. Whole megabytes would also show a file one byte over the limit as `got 25 MB, limit 25 MB`, so consider logging bytes.
- **The two CI tests:** they check ADR-0001 R1 and ADR-0001 R4 rather than add requirements, so I listed them as useful cases in the implementation notes. Once they exist, add them by name in a **Confirmation** section.
- **The owner and approver:** the repository has no convention for recording them, so `@media-lead` and the platform team's approval are not in the metadata. If you want those fields in your records, I can add them.
