### File: docs/adr/0001-refuse-uploads-over-upload-max-mb.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` megabytes with HTTP 413

## Status

Proposed

### Owner

`media-lead`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R4.

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`. `internal/config` reads
the settings from environment variables in `loadSettings`, which parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`.

## Decision

We will refuse an upload larger than the limit set in `UPLOAD_MAX_MB` with HTTP 413 before any of its body is stored, and
we will stop the start when `UPLOAD_MAX_MB` holds a value that cannot be a limit.

### Terms

- **limit**: the value of `UPLOAD_MAX_MB`, in megabytes.
- **megabyte**: `<bytes per megabyte>` bytes. O1 settles the number.
- **upload size**: the number of bytes in the content of the file that a client sends in `POST /files`. O2 settles
  whether the framing of the request body counts.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). `POST /files` responds with HTTP 413 to a request whose upload size is greater than the limit, and
  stores no part of its body.
- **R2** (`upload`). When `POST /files` responds with HTTP 413 because the upload size is greater than the limit, the
  service logs the refusal at `info` level, and the log record gives the upload size and the limit, both in megabytes.

#### The setting

- **R3** (`config`). The limit is the value of `UPLOAD_MAX_MB`, and it is 25 megabytes where `UPLOAD_MAX_MB` is not set.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal integer, or that lies outside the range of the
  integer type in which `loadSettings` stores the setting, stops the start.

### Implementation notes

Adds no requirement. The existing parse of integer settings in `loadSettings` already rejects a value that is not a
decimal integer or that does not fit in an `int32`, so R4 needs no new parsing.

Two tests cover the rules:

- A test that uploads a file one byte over the limit and expects 413. The single byte puts the test on the boundary of
  R1.
- A test that starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop.

Each test joins **Confirmation** once it exists.

### Justification

Refusing before the body is stored keeps the object store free of files that the service would reject anyway (R1). An
invalid `UPLOAD_MAX_MB` stops the start, so a misconfigured deployment fails when it is deployed and not at the first
upload (R4). The limit comes from a setting, so an operator changes it without a code change (R3).

## Consequences

Negative:

- The limit is a whole number of megabytes, so a limit finer than one megabyte cannot be set (R3).
- The log record of a refusal is at `info` level, so an alert that watches `warn` and `error` levels does not see refused
  uploads (R2).

## Open points

- **O1.** Is a megabyte 1000000 bytes or 1048576 bytes? The platform team and `media-lead` decide. It affects R1, R2,
  and R3, and fixes which upload is one byte over the limit.
- **O2.** Does the upload size count only the bytes of the file content, as assumed here, or the whole request body
  including multipart framing? `media-lead` decides. It affects R1 and R2.
- **O3.** Are `UPLOAD_MAX_MB=0` and a negative value valid? The answers under consideration are to accept them, which
  refuses every upload, or to stop the start. `media-lead` decides. It affects R4.
````

### Message to the user

I wrote ADR-0001 with status `Proposed`. Three open points block acceptance (O1 to O3, below). I used `docs/adr/` and the first number because the repository has no records.

**Notes I left out of this record.** Each is a separate decision with its own reason to change, so I did not write them unasked. Do you want me to write them?
- **Settings errors.** `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before it exits. This is a decision about configuration loading in general. It is not part of the upload limit.
- **Integration tests.** They move from the in-memory fake to a MinIO container. This is a decision about how the system is tested.

**Tests.** The two CI tests (one byte over the limit, and `UPLOAD_MAX_MB=abc`) check R1 and R4, so they are not rules. I put them in Implementation notes. Each goes under Confirmation once it exists.

**Questions**
1. **O1:** Is a megabyte 1000000 or 1048576 bytes? The "one byte over" test depends on it, and the notes don't say.
2. **O2:** Does the upload size count the file content only, or the whole request body? I assumed the file content only.
3. **O3:** Should `UPLOAD_MAX_MB=0` or a negative value be valid? The notes don't say.
4. What is the platform team's GitHub account? I left a placeholder in **Participants and approvers**. The notes say the team approves, but the record stays `Proposed` until the open points are closed. After that, set `Accepted` and add the Date.
5. Does any program match the log text `file too large: got <n> MB, limit <m> MB`? I assumed none does, so R2 requires only the level, the upload size, and the limit. If something matches it, R2 must quote the text.
6. Did the service have an upload limit before this? If it had none, or a different default, existing installations will start refusing uploads over 25 MB. In that case, the record needs a rule for what they get on upgrade.
7. May I add a reading guide (`README.md` in `docs/adr/`) and an agent-instructions paragraph? A guide commits the team to ending every commit message and pull request description with `Implements:` and `Defers:` trailers for code under the mapped paths. Until then, I tagged layers by component (`upload`, `config`).

**Other points**
- **Upper bound.** I left the maximum of 2147483647 out of the rules. It comes from the `int32` type, and no record or contract decides it. R4 says "outside the range of the integer type". I suggest listing the bound on a page of limits for the service.
- **Justification.** The notes give no reasons, so the ones in the Justification are my inferences. Please correct them.
