### File: docs/adr/0001-refuse-uploads-larger-than-the-limit.md

````markdown
# Refuse an upload larger than a configured limit with HTTP 413

## Status

Proposed

## Context

media-store keeps the files that users upload over HTTP in an object store. `internal/upload` handles `POST /files`, and
`internal/config` reads the settings from environment variables when the service starts.

## Decision

We will refuse an upload that is larger than a limit with HTTP 413 before storing it, and let the operator set that
limit with `UPLOAD_MAX_MB`.

### Terms

- **upload**: the content of a file that a `POST /files` request sends. Its size excludes the request headers and any
  multipart boundaries and part headers.
- **megabyte**: 1000000 bytes.
- **limit**: the upload size that R2 and R3 set.
- **stops the start**: the process exits before it serves a request. `internal/config` meets a rule with this outcome by
  returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When a `POST /files` request sends an upload larger than the limit, the service responds with HTTP
  413 and writes no part of that upload to the object store.

#### Setting the limit

- **R2** (`config`). `UPLOAD_MAX_MB` sets the limit as a whole number of megabytes.
- **R3** (`config`). Where `UPLOAD_MAX_MB` is not set, the limit is 25 megabytes, including after an upgrade from a
  version that did not have the setting.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal integer, or that is larger than the setting can
  hold, stops the start.

#### Logging a refusal

- **R5** (`upload`). When the service refuses an upload because it is larger than the limit, it logs a record at `info`
  level that gives the size of the upload and the limit.
- **R6** (`upload`). The message of the log record for an upload refused as larger than the limit is
  `file too large: got <n> MB, limit <m> MB`, where `<n>` is the size of the upload and `<m>` is the limit, both in
  megabytes.

### Implementation notes

Adds no requirement. Convert the limit to bytes in `int64`: a limit of a few thousand megabytes no longer fits in an
`int32` once it is expressed in bytes. Where the request does not declare the size of the file, read at most one byte
past the limit to decide whether to refuse the upload. The `Content-Length` of a multipart request also counts the
boundaries and part headers, so it can exceed the limit when the file does not.

## Consequences

Negative:

- After an upgrade, an installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 megabytes,
  including sizes it accepted before (R3). An operator who needs larger uploads has to raise the setting.
- Where the request does not declare the size of the file, the service has to hold up to the limit in memory or on local
  disk for each concurrent upload before it writes to the object store. This cost keeps refused uploads out of the
  object store (R1).

## Open points

- **O1.** Is a megabyte 1000000 bytes or 1048576 bytes? The record assumes 1000000. The platform team decides. Affects
  R1, R2, R3, R5, and R6.
- **O2.** Does a program, such as an alert or a log query, match the text of the refusal message? If one does, R6 stays.
  If none does, R6 is removed, and the wording is left to the code. The platform team decides. Affects R6.
- **O3.** How is `<n>` rounded? Rounding down reports an upload one byte over a limit of 25 megabytes as
  `got 25 MB, limit 25 MB`. The answers are to round up to a whole megabyte or to print decimals. The platform team
  decides. Affects R6.
- **O4.** Which size does the log record give when the request does not declare the size of the file? The answers are the
  number of bytes read before the refusal, or the full size, which requires reading the rest of the file. The platform
  team decides. Affects R5 and R6.
````

### Message to the user

I drafted `docs/adr/0001-refuse-uploads-larger-than-the-limit.md`, the first record in the repository. It covers the upload limit only. I kept it `Proposed` because four open points block acceptance, even with the platform team's approval.

**Questions for the platform team**

1. ADR-0001 O1: is a megabyte 1000000 or 1048576 bytes? I assumed 1000000. The test that uploads one byte over the limit depends on the answer.
2. ADR-0001 O2: does an alert or log query match the text `file too large: got <n> MB, limit <m> MB`? If not, I would remove ADR-0001 R6 and leave the wording to the code. ADR-0001 R5 would still require the size, the limit, and the `info` level.
3. ADR-0001 O3: should `<n>` be rounded up or printed with decimals? If it is rounded down, a file one byte over the limit is logged as `got 25 MB, limit 25 MB`.
4. ADR-0001 O4: which size should be logged when the request does not declare the file's size: the bytes read so far, or the full size?

**Questions for you**

1. Why does the service need a limit, why is the default 25, and did the meeting weigh other options? The notes don't say, so the record has no justification or alternatives.
2. Should `UPLOAD_MAX_MB=0` mean "no limit"? As written, zero or a negative value refuses every non-empty upload. I added no rule for it because the first upload would reveal the mistake.
3. Shall I draft these two decisions as separate records? They concern more than the upload limit and can change independently of it.
   - **Report all invalid settings at once:** `loadSettings` returns every invalid setting in one error, and `main` logs it at `error` level before exiting. This applies to every setting. ADR-0001 R4 says only that an invalid `UPLOAD_MAX_MB` stops the start.
   - **Run the integration tests against MinIO:** the tests use a MinIO container instead of the in-memory fake.
4. Do you want a guide in `docs/adr/README.md` so that changes can be checked against the numbered rules? It would commit the team to ending every commit message and pull request description for the code it covers with `Implements` and `Defers` trailers. I have not added one.

**Left out of the record**

- **The maximum of 2147483647:** it comes from the `int32` type, so ADR-0001 R4 refers only to a value larger than the setting can hold. I suggest a page of limits that lists this maximum for `UPLOAD_MAX_MB` and names `int32` as its source.
- **The two CI tests:** they check rules rather than add requirements. Once they exist, add them under **Confirmation**: the 413 test for ADR-0001 R1 and the `UPLOAD_MAX_MB=abc` test for ADR-0001 R4.
- **The owner `@media-lead` and the platform team as approver:** the repository has no convention that asks for these fields. If you want them in your records, I can add them.
