### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse uploads larger than the limit that `UPLOAD_MAX_MB` sets

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: proposes the record.
- Platform team: approves R1 to R5.

## Context

The service stores files that users upload with `POST /files`. `internal/config` reads its settings from environment
variables in `loadSettings`, and it parses each integer setting with a 32-bit limit and stores it in an `int32`.

## Decision

We will refuse an upload that is larger than the upload limit, with HTTP 413 and before the body is stored. The limit is
set in megabytes by `UPLOAD_MAX_MB`, and its default is 25.

### Terms

- **upload**: the body of a request to `POST /files`.
- **megabyte**: 1048576 bytes. O1 asks whether this is the intended size.
- **upload limit**: the number of megabytes that `UPLOAD_MAX_MB` sets, or that R4 gives where `UPLOAD_MAX_MB` is not
  set.
- **stops the start**: the process exits before it serves a request. A parser meets a rule that stops the start by
  returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When a request to `POST /files` has a body larger than the upload limit, the service responds with
  HTTP 413 and does not store the body.
- **R2** (`upload`). When the service responds with HTTP 413 to an upload larger than the upload limit, it logs the
  refusal at `info` level and states the size of the upload and the upload limit, both in megabytes.

#### The setting `UPLOAD_MAX_MB`

- **R3** (`config`). The service reads the upload limit from the environment variable `UPLOAD_MAX_MB`, as a number of
  megabytes written in base 10.
- **R4** (`config`). Where `UPLOAD_MAX_MB` is not set, the upload limit is 25 megabytes.
- **R5** (`config`). Where `UPLOAD_MAX_MB` is set to a value that is not a whole number from <lowest accepted value> to
  2147483647, the service stops the start. Such a value is, for example, `abc` or a number larger than 2147483647.

### Implementation notes

Adds no requirement. The 32-bit integer parsing that the settings already use gives the upper bound of R5. Convert the
limit to bytes in a 64-bit integer, because the largest accepted value in bytes does not fit in 32 bits. A log message
such as `file too large: got <n> MB, limit <m> MB` states what R2 asks for.

### Justification

A refusal before the body is stored keeps an upload that is too large out of the object store (R1). A setting that
stops the start on an invalid value shows the mistake at deployment, and a fallback to the default would run the service
with a limit that nobody chose (R5). The default lets an installation that sets nothing run with a defined limit (R4).
The meeting notes do not state these reasons, so the owner confirms them.

### Alternatives considered

- **A1. Replace an invalid `UPLOAD_MAX_MB` with the default of 25 and log a warning.** Rejected by R5: the service would
  run with a limit that the operator did not set.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses uploads larger than 25 megabytes (R1, R4).
- A mistyped `UPLOAD_MAX_MB` keeps the service from starting (R5).

Follow-ups:

- Add a test in `test/integration` that uploads a file one byte over the upload limit and expects HTTP 413 (R1). Add a
  test that starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop (R5). Add both to **Confirmation** when
  they land.
- Decide in separate records that `loadSettings` returns every invalid setting in one error, which `main` logs at
  `error` level before it exits, and that the integration tests run against a MinIO container.

## Open points

- **O1.** Is a megabyte 1048576 bytes or 1000000 bytes? The record assumes 1048576. `@media-lead` decides. It affects R1,
  R2, and the one-byte-over test.
- **O2.** Which is the lowest accepted value of `UPLOAD_MAX_MB`: 0 or 1? Does a negative number stop the start? The
  answers under consideration are "0 and up" and "1 and up", and a negative number stops the start under both.
  `@media-lead` decides. It affects R5.
````

### Message to the user

I wrote one record, `docs/adr/0001-limit-upload-size.md`, with status `Proposed`. Two open points block acceptance:

- **O1:** is a megabyte 1048576 or 1000000 bytes? I assumed 1048576.
- **O2:** what is the lowest accepted `UPLOAD_MAX_MB`? The notes give only the upper bound, and `strconv.ParseInt` also accepts 0 and negative numbers. R5 has the placeholder `<lowest accepted value>` until this is settled.

I left the meeting notes' other two decisions out of this record, because each has its own reason to change:

- `loadSettings` collecting every invalid setting into one error, which `main` logs at `error` level before it exits.
- Moving the integration tests from the in-memory fake to a MinIO container.

I can write each as its own record. Do you want them?

I made these choices and omissions:

- **Log wording:** R2 requires the `info` level and the size and limit in megabytes, but not the exact text. The wording is an implementation note.
- **Tests:** the two CI tests are listed under Follow-ups. They become **Confirmation** entries once they land.
- **Reasons:** the notes give no reasons, so the Justification is my inference from the shape of the decision. Please confirm it.
- **Upgrade behavior:** I don't know whether installations had a limit before. If they didn't, the new 25 MB default changes behavior for them, and the record should say so. Tell me which it is.

Questions for you:

1. What is the GitHub handle of the platform team? I wrote "Platform team" without one.
2. Do you want a reading guide, a `README.md` beside `docs/adr/`? It would commit the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers. It would also need a short paragraph in `AGENTS.md`. I added neither. The layer tags `upload` and `config` in the rules refer to `internal/upload` and `internal/config`, and the guide would define them.
