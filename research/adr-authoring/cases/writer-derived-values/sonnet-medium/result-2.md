### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` with HTTP 413

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R4.

## Context

The service stores files that users upload over HTTP to `POST /files`. `internal/config` reads its settings from
environment variables in `loadSettings`. `loadSettings` parses each integer setting with `strconv.ParseInt(value, 10, 32)`
and stores it in an `int32`, so an integer setting holds at most 2147483647.

## Decision

We will refuse an upload larger than a limit set in megabytes by `UPLOAD_MAX_MB`, with HTTP 413 and before the service
stores its body. The limit is 25 MB where the setting is unset, and the service stops its start where the setting is
invalid.

### Terms

- **upload limit**: the value of `UPLOAD_MAX_MB` in megabytes, or 25 where `UPLOAD_MAX_MB` is unset.
- **MB**: `<bytes per megabyte>` bytes (O2).
- **upload size**: the size in bytes of the file content in the body of a `POST /files` request (O4).
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### The limit

- **R1** (`config`). `UPLOAD_MAX_MB` sets the upload limit in MB, and the upload limit is 25 MB where `UPLOAD_MAX_MB` is
  unset.
- **R2** (`upload`). `POST /files` answers with HTTP 413 and stores no part of the body when the upload size is larger
  than the upload limit. It does not refuse an upload for its size when the upload size is not larger than the upload
  limit.
- **R3** (`upload`). When `POST /files` refuses an upload under R2, it logs at `info` level
  `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size and `<m>` is the upload limit, both in MB
  (O3).

#### An invalid value

- **R4** (`config`). The service stops the start when `UPLOAD_MAX_MB` is set to a value that is not a decimal integer from
  `<minimum value>` to 2147483647 (O1).

### Implementation notes

Adds no requirement. Compare the upload size with the upload limit in 64-bit arithmetic, because the largest valid
`UPLOAD_MAX_MB` multiplied by the bytes in a megabyte does not fit in an `int32`. Count the bytes of a body without a
declared length while reading it, so that an oversized upload is refused before it is stored.

Add two tests to CI: an integration test that uploads a file one byte over the upload limit and expects 413, and a test
that starts the service with `UPLOAD_MAX_MB=abc` and expects the process to exit.

### Justification

An upload refused before it is stored costs no storage and no cleanup (R2). A fixed default gives every deployment a
limit without configuration (R1). A service that stops its start on an invalid value shows the mistake at deployment,
not at the first large upload (R4). A refusal at `info` level records an expected client error without raising error
alerts (R3).

### Alternatives considered

- **A1. Fall back to the default of 25 MB when `UPLOAD_MAX_MB` is invalid.** Rejected by R4: the service would run with
  a limit that the operator did not choose, and the mistake would go unnoticed.

## Consequences

Negative:

- The limit is a whole number of megabytes, so it cannot be set with finer granularity (R1, R4).
- A refused upload appears in the logs at `info` level, so an alert on `error` entries does not report it (R3).
- A deployment with an invalid `UPLOAD_MAX_MB` does not start (R4).

## Open points

- **O1.** Which smallest value of `UPLOAD_MAX_MB` is valid: 0, 1, or another? A limit of 0 or less refuses every upload.
  The platform team decides. It affects R4.
- **O2.** How many bytes does 1 MB have: 1000000 or 1048576? The platform team decides. It affects R2, R3, and the term
  **MB**.
- **O3.** Does any program match the log text `file too large: got <n> MB, limit <m> MB`, and how is `<n>` rounded when
  the upload size is not a whole number of megabytes? If no program matches the text, R3 keeps only what the reader
  finds: the upload size and the upload limit. `@media-lead` decides. It affects R3.
- **O4.** Is the upload size the size of the file content, or the size of the whole request body with its multipart
  framing? The record assumes the file content. `@media-lead` decides. It affects R2 and R3.
````

### Message to the user

I wrote one record, `docs/adr/0001-limit-upload-size.md`, with the status `Proposed`. The repository has no records, so I used the default location, filename pattern, and the whole template.

**Split proposals.** The notes hold three decisions, and I wrote only the first. Each of the others has its own reason to change.

1. Settings loading: `loadSettings` collects every invalid setting and returns them in one error, and `main` logs it at `error` level before it exits. This applies to every setting, not only `UPLOAD_MAX_MB`, so I propose a record titled something like "Report all invalid settings in one error at start".
2. Test infrastructure: the integration tests move from the in-memory fake to a MinIO container. I propose a record titled something like "Run the integration tests against MinIO".

Tell me if you want either one written.

**Tests.** The two CI tests are in **Implementation notes**, not in **Rules**. They only check R2 and R4. **Confirmation** is left out because it lists checks that exist. Add the entries when the tests land.

**Open points.** The record stays `Proposed` until these are answered:

- **O1:** the smallest valid value of `UPLOAD_MAX_MB`. The notes give only the upper bound, and `ParseInt` accepts 0 and negative numbers today.
- **O2:** whether 1 MB is 1000000 or 1048576 bytes. The "one byte over the limit" test needs this.
- **O3:** whether anything matches the log text, and how `<n>` is rounded. I kept the literal text in R3 until this is answered.
- **O4:** whether the upload size is the file content or the whole request body. I assumed the file content.

**Questions for you:**

- What is the account of the platform team, for **Participants and approvers**? I left a placeholder.
- Do you want a reading guide in a `README.md` under `docs/adr/`, plus a paragraph in your agent instructions? That would commit the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers. I didn't add it. Because there is no guide, the rule tags `config` and `upload` are the component names from the repository facts. They are not mapped to paths.

**Reasoning I added.** The notes gave no reasons. The **Justification**, the alternative A1 (fall back to the default on an invalid value), and the **Negative** consequences are my inferences. Please correct them if the meeting said otherwise.

**Left out.** I left out the `error`-level logging in `main`. It belongs to the settings-loading record. I also left out the 413 and `UPLOAD_MAX_MB=abc` tests as rules, for the reason given under **Tests**.
