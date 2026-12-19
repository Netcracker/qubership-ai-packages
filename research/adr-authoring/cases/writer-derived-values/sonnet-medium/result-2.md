### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse uploads larger than `UPLOAD_MAX_MB` megabytes with HTTP 413

## Status

Proposed

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`. `internal/config` reads
the settings from environment variables in `loadSettings`. It parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores the result in an `int32`. `strconv.ParseInt` with a bit size of 32 returns
an error for a value outside the `int32` range (Go `strconv` documentation).

## Decision

We will refuse an upload larger than a limit that `UPLOAD_MAX_MB` sets in megabytes, with HTTP 413 and before the
service stores the body. We will stop the start of the service where `UPLOAD_MAX_MB` is not a valid value.

### Terms

- **upload**: a `POST /files` request.
- **upload size**: the number of bytes in the body of an upload. O3 asks whether a wrapper around the file counts.
- **megabyte**: `<bytes per megabyte>` bytes. O1 asks for the value.
- **limit**: the value of `UPLOAD_MAX_MB`, or the default of R2, in megabytes.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### The limit

- **R1** (`internal/config`). The limit is the value of `UPLOAD_MAX_MB`, in megabytes.
- **R2** (`internal/config`). Where `UPLOAD_MAX_MB` is unset, the limit is 25 megabytes.
- **R3** (`internal/config`). A value of `UPLOAD_MAX_MB` that is not a decimal integer, or that is larger than the
  largest value of the integer type that holds the setting, stops the start.

#### Refusing an upload

- **R4** (`internal/upload`). When the upload size is larger than the limit, `POST /files` responds with HTTP 413 and
  does not store the body.
- **R5** (`internal/upload`). When `POST /files` refuses an upload under R4, `internal/upload` writes one log record at
  `info` level with the text `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size in megabytes
  and `<m>` is the limit in megabytes.

### Implementation notes

Adds no requirement. Compute the limit in bytes in a 64-bit integer. A limit held in megabytes in an `int32` overflows
that type once it is multiplied by the bytes per megabyte.

To meet R4, compare a declared `Content-Length` with the limit before reading the body. Wrap the body in a reader that
fails once it passes the limit, such as `http.MaxBytesReader`, so that an upload with no declared length is cut off too.
An upload that streams into the object store before the reader fails must be abandoned there, so that no part of the
body stays stored.

Two tests cover the rules. One uploads a file one byte over the limit and expects 413 (R4). The other starts the
service with `UPLOAD_MAX_MB=abc` and expects it to stop (R3). Add each to **Confirmation** when it lands in CI.

### Justification

The meeting notes record the decision without reasons. Two reasons follow from the rules. Refusing before the body is
stored (R4) keeps an oversized upload out of the object store. Stopping the start on an invalid value (R3) shows a
wrong setting when the service is deployed, not at the first upload.

### Alternatives considered

- **A1. Read and store the body, then compare its size with the limit.** Rejected by R4. The notes record no further
  reason.
- **A2. Replace an invalid `UPLOAD_MAX_MB` with the default and start anyway.** Rejected by R3. The notes record no
  further reason.

## Consequences

Negative:

- An installation that leaves `UPLOAD_MAX_MB` unset refuses every upload larger than 25 megabytes (R2, R4).

Follow-ups:

- Add the largest value that the type of `UPLOAD_MAX_MB` holds to a page of limits, with the type that sets it.

## Open points

- **O1.** How many bytes is a megabyte: 1000000 or 1048576? `@media-lead` decides. It fixes the limit in bytes and
  affects R1, R2, R4, and R5.
- **O2.** What happens to an `UPLOAD_MAX_MB` of zero or a negative number? Either it stops the start, or it is accepted
  and, for zero, refuses every upload. `@media-lead` decides. It affects R3.
- **O3.** Is the upload size the size of the request body, or the size of the file inside it where the request wraps
  the file, as `multipart/form-data` does? `@media-lead` decides. It affects R4 and R5.
- **O4.** Does any program match the text of the log record, such as an alert? If none does, the wording leaves R5,
  which then keeps the level and the two values. How `<n>` is rounded is also open. `@media-lead` decides. It affects
  R5.
````

### Message to the user

I wrote `docs/adr/0001-limit-upload-size.md` as `Proposed`. The repository has no records, so I used `docs/adr/` and the template. I left out the date because the record isn't accepted. Four open points block acceptance (O1 to O4 in the record).

**What I left out of this record**

- **Settings error handling.** You asked that `loadSettings` collect every invalid setting into one error and that `main` log it at `error` level. That covers all settings, not only the upload limit, and it changes for a different reason. I propose a second record for it and haven't written it.
- **MinIO.** Moving the integration tests from the in-memory fake to a MinIO container is a decision about how the system is tested. It also needs its own record, which I haven't written.
- **The two CI tests.** A requirement that only asks for a test of a rule isn't a rule of its own. I named both tests in **Implementation notes**. Each test goes into **Confirmation** when it lands.
- **The `int32` maximum.** I didn't copy 2147483647 into the record, because it comes from the type and not from a decision. R3 names the value it limits without the number. Please add the bound, with the type that sets it, to a page of limits, for example `docs/limits.md`. The record lists this under Follow-ups.

**Questions**

1. **Megabyte size (O1).** Is a megabyte 1000000 or 1048576 bytes? The one-byte-over test depends on it.
2. **Zero and negative values (O2).** Should an `UPLOAD_MAX_MB` of zero or a negative number stop the start?
3. **What the size counts (O3).** Does the upload size count the whole request body, or only the file inside it?
4. **Log text (O4).** Does any alert or other program match the `file too large: got <n> MB, limit <m> MB` log text? I kept the text in R5 because I can't tell. If nothing matches it, I'd drop the wording and keep the level and the two values. How `<n>` is rounded is also open.
5. **Existing limit.** Does the service already have an upload limit or an `UPLOAD_MAX_MB` setting? If it does, the upgrade behavior needs a rule: what an installation gets when it already holds a value or has no limit today. If it doesn't, the record is complete on this point.
6. **Owner and approvers.** I left out **Owner** and **Participants and approvers**, because the convention writes them only where the repository asks for them. Should I add `@media-lead` as owner and the platform team as approver?
7. **Reading guide.** I didn't add a guide to `docs/adr/README.md`. A guide commits the team to ending every commit message and pull request description for governed code with `Implements:` and `Defers:` trailers. Do you want one? Until it exists, the rule layers use the package names `internal/config` and `internal/upload`.

The notes give no reasons for the decision. The Justification and the two alternatives therefore only restate what R3 and R4 imply. Please add the real reasons if you have them.
