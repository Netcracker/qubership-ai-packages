### File: docs/adr/0001-refuse-uploads-over-upload-max-mb.md

````markdown
# Refuse an upload larger than UPLOAD_MAX_MB with HTTP 413

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R4.
- Owner, `@media-lead`: responsible for this record and answers the open points.

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`. `internal/config` reads
the settings from environment variables in `loadSettings`. For each integer setting, `loadSettings` calls
`strconv.ParseInt(value, 10, 32)` and stores the result in an `int32`.

## Decision

We will refuse every upload larger than the limit that `UPLOAD_MAX_MB` sets, with HTTP 413 and before the service stores
the body, and we will stop the start when `UPLOAD_MAX_MB` holds a value the service cannot use.

### Terms

- **upload**: a request to `POST /files`.
- **upload size**: the number of bytes of file content in an upload. O3 asks what counts as file content.
- **megabyte**: `<bytes per megabyte>` bytes. O1 asks for the value.
- **limit**: the number of megabytes that `UPLOAD_MAX_MB` sets, or the default of R1.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### The setting

- **R1** (`config`). Where `UPLOAD_MAX_MB` is unset, the limit is 25 megabytes.
- **R2** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal integer, or that is larger than the largest
  integer the service accepts for the setting, stops the start. O2 asks about zero and negative values.

#### Refusing an upload

- **R3** (`upload`). The upload handler responds with HTTP 413 to an upload whose upload size is larger than the limit,
  and does not store the body of that upload in the object store.
- **R4** (`upload`). When the upload handler responds with HTTP 413 because an upload size is larger than the limit, it
  logs one record at `info` level that carries the upload size in megabytes and the limit in megabytes. O4 asks whether
  a program matches the text.

### Implementation notes

Adds no requirement. Keep the rejection in the upload handler, so the body is never passed to the object store. The
current log text is `file too large: got <n> MB, limit <m> MB`.

Two tests in CI cover the rules. One uploads a file one byte over the limit and expects 413. The other starts the
service with `UPLOAD_MAX_MB=abc` and expects the process to exit.

### Justification

An upload that exceeds the limit is refused before it is stored, so the object store never holds a file the service
rejects (R3). A value that the service cannot use stops the start, so a wrong deployment shows at deploy time and not at
the first large upload (R2). A client sent the oversized upload, so the refusal is logged at `info` and not at `error`
(R4). A default makes the limit apply where an operator sets nothing (R1).

### Alternatives considered

- **A1. Store the body, then delete it when its size exceeds the limit.** Rejected by R3: the object store would
  receive data that the service then discards.
- **A2. Fall back to the default when `UPLOAD_MAX_MB` is not a number or is too large.** Rejected by R2: the service
  would run with a limit the operator did not choose and would not report it.

## Consequences

Negative:

- An installation that sets no `UPLOAD_MAX_MB` gets the limit of R1, so an upload larger than 25 megabytes that is
  accepted today receives HTTP 413 (R1, R3). The CI test for R3 shows the case.
- An operator who sets `UPLOAD_MAX_MB` to a non-number or an oversized value gets a service that does not start (R2).

Follow-ups:

- Add the largest accepted value of `UPLOAD_MAX_MB` to a page of limits for the service, because R2 cites no other
  source for it.

## Open points

- **O1.** How many bytes is a megabyte: 1000000 or 1048576? `@media-lead` decides. It affects R3 and the CI test that
  uploads one byte over the limit.
- **O2.** What does the service do with `UPLOAD_MAX_MB` set to zero or a negative integer: stop the start, or accept it?
  `ParseInt` accepts both, and a limit of zero or less would refuse every upload. `@media-lead` decides. It affects R2.
- **O3.** What counts as file content for the upload size: the bytes of the file part only, or the whole request body
  including multipart framing? How does the handler treat an upload that declares no length, where the size is known
  only after part of the body has been read? `@media-lead` decides. It affects R3 and R4.
- **O4.** Does any program, such as a log alert, match the text `file too large: got <n> MB, limit <m> MB`? If so, the
  text becomes part of R4. `@media-lead` decides.
````

### Message to the user

I wrote one record, `docs/adr/0001-refuse-uploads-over-upload-max-mb.md`, with the status `Proposed`. The repository had no records, so I used the default location and the full template.

**Split proposals.** The meeting notes cover three decisions, and I wrote only the first. Each of the other two changes for its own reasons, so I'd write each as its own record if you want them:

- **Settings validation:** `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before it exits. This applies to all settings, not just `UPLOAD_MAX_MB`.
- **Integration test backend:** the integration tests in `test/integration` move from the in-memory fake to a MinIO container.

**Rules and wording.**

- R2 says only that `UPLOAD_MAX_MB` stops the start on a bad value. How `main` logs the error belongs to the settings-validation record.
- The notes give no reasons, so the Justification and the two alternatives (A1, A2) are mine. Please check them.
- The notes give the log text `file too large: got <n> MB, limit <m> MB`. R4 requires only that the record carries the upload size and the limit at `info` level. The wording stays in the code unless O4 says a program matches it.

**Questions that block acceptance.** Each is an open point in the record, and `@media-lead` decides all four:

1. O1: does a megabyte mean 1000000 or 1048576 bytes? `<bytes per megabyte>` is a placeholder until you answer.
2. O2: what happens to zero and negative values of `UPLOAD_MAX_MB`? The notes don't say.
3. O3: what counts as the upload size, and how is an upload with no declared length treated?
4. O4: does any program match the log text?

**Other questions.**

- Please give me the platform team's GitHub account for **Participants and approvers**. I left a placeholder.
- Did the service enforce an upload limit before this change? R1 introduces a default of 25 MB. If the answer is no, uploads above 25 MB start receiving 413 on installations that set nothing. The Negative section states this case, and I need the answer to confirm it.

**Limit of the setting.** The maximum value comes from the `int32` type, which no record or contract decides. R2 therefore names the bound without copying the number. I suggest adding 2147483647 for `UPLOAD_MAX_MB` to a page of limits (Follow-up).

**Confirmation.** I left this section out because the two CI tests don't exist yet. I described them under Implementation notes, and their entries join Confirmation when they land.

**Reading guide.** I did not add a reading guide, because it commits the team to ending every commit message and PR description with `Implements:` and `Defers:` trailers for code under the paths it maps. Do you want one? If so, I would also add a paragraph to the agent instructions. Until then, the layer tags `config` and `upload` match the `internal/config` and `internal/upload` packages.
