### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` megabytes with HTTP 413

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team: approves R1 to R4.

## Context

The service stores files that users upload with `POST /files`, handled by `internal/upload`. `internal/config` reads
the settings from environment variables in `loadSettings`. For each integer setting, `loadSettings` calls
`strconv.ParseInt(value, 10, 32)` and stores the result in an `int32`.

## Decision

We will refuse an upload larger than the upload limit with HTTP 413 before the service stores it. Operators set the
limit in megabytes with `UPLOAD_MAX_MB`, and its default is 25.

### Terms

- **upload size**: the number of bytes of the file content that a client sends in a `POST /files` request. O3 asks
  whether the multipart framing counts.
- **megabyte**: `<bytes per megabyte>` bytes. O1 asks for the value.
- **upload limit**: the largest upload size that the service accepts, in bytes. R1 sets it.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### The upload limit

- **R1** (`config`). The upload limit is the value of `UPLOAD_MAX_MB` in megabytes, and it is 25 megabytes where
  `UPLOAD_MAX_MB` is unset.
- **R2** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal integer from `<lowest accepted value>` to
  2147483647 stops the start. O2 asks for the lowest accepted value.

#### Refusing an upload

- **R3** (`upload`). A `POST /files` request whose upload size is larger than the upload limit gets HTTP 413, and
  none of the upload is stored.
- **R4** (`upload`). For each upload that R3 refuses, the service writes one log record at `info` level that gives
  the upload size and the upload limit in megabytes.

### Implementation notes

Adds no requirement. Convert the limit to bytes in a 64-bit integer: 2147483647 megabytes does not fit in an `int32`
of bytes. Reject an oversized upload from its declared length where the request has one, and count the bytes read where
it has none, so that the refusal comes before the object store receives the body.

Add two tests to CI: one uploads a file one byte over the upload limit and expects 413, and one starts the service with
`UPLOAD_MAX_MB=abc` and expects it to stop. Name them under **Confirmation** when they land.

### Justification

A limit that an operator sets per deployment, with a default, fits deployments of different sizes (R1). An invalid
value that stops the start shows the mistake at deploy time and not on the first large upload (R2). Refusing before the
body is stored keeps a refused upload from taking space in the object store (R3). The log record lets an operator tell
a refused upload from other 4xx responses (R4).

### Alternatives considered

The meeting notes record no rejected option.

## Consequences

Negative:

- An existing installation whose `UPLOAD_MAX_MB` is not a valid value stops at start after this change (R2). One that
  leaves it unset gets a limit of 25 megabytes and receives 413 for larger uploads (R1, R3).

## Open points

- **O1.** How many bytes are in a megabyte: 1048576 (MiB) or 1000000 (MB). `@media-lead` decides. It affects R1, R3,
  and R4, and it decides what "one byte over the limit" means in the CI test.
- **O2.** The lowest accepted value of `UPLOAD_MAX_MB`: 0, 1, or another value. The notes give only the upper bound.
  `@media-lead` decides. It affects R2.
- **O3.** Whether the upload size is the file content alone (assumed here) or the whole request body, including the
  multipart framing. `@media-lead` decides. It affects R3 and R4.
- **O4.** Whether a program, such as a log-based alert, matches the text `file too large: got <n> MB, limit <m> MB`. If
  one does, the text becomes part of R4. `@media-lead` decides. It affects R4.
````

### Message to the user

I wrote one record, `docs/adr/0001-limit-upload-size.md`, with the status `Proposed`. The platform team's approval is in the notes, but four open points block `Accepted`. I added no Date heading, because it is only added on acceptance.

**Questions**
- **O1:** Is a megabyte 1048576 bytes or 1000000 bytes? R1, R3, R4, and the one-byte-over test all depend on it.
- **O2:** What is the lowest accepted `UPLOAD_MAX_MB`? The notes give only the upper bound, 2147483647.
- **O3:** Does the upload size count only the file content, or the whole request body including the multipart framing? I assumed file content.
- **O4:** Does anything match the log text `file too large: got <n> MB, limit <m> MB`? If nothing does, I leave the wording to the code, and R4 fixes only the level and the content. If something does, the text goes into R4.
- What is the platform team's GitHub account for **Participants and approvers**? I wrote the team's name only.
- Do you want a reading guide in `docs/adr/README.md`? It would map layers to paths and commit the team to the `Implements` and `Defers` trailers on every change to the code it maps. I left it out. The layer tags `config` and `upload` are my names for `internal/config` and `internal/upload`, so rename them if you add a guide.

**Split proposed**

Two items in the notes are separate decisions, so I did not write them into this record:
- **Settings validation:** `loadSettings` collects every invalid setting and returns them in one error, and `main` logs it at `error` level before it exits. This covers all settings, so it changes for a different reason than the upload limit. Proposed record: "Report every invalid setting in one error at start".
- **Integration tests:** moving `test/integration` from the in-memory fake to a MinIO container. This is a decision about how the system is tested. Proposed record: "Run the integration tests against MinIO".

Tell me if you want me to write either.

**Other notes**
- **Confirmation:** I left this section out. The two CI tests (one byte over the limit expects 413, `UPLOAD_MAX_MB=abc` stops the start) don't exist yet, so they sit in **Implementation notes**. Add them to **Confirmation** once they land.
- **Alternatives:** The notes record no rejected option, and I invented none.
- **Justification:** The notes give no reasons, so the reasons there are my inference. Please correct them.
