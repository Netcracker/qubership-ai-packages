### File: docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md

````markdown
# Refuse uploads larger than `UPLOAD_MAX_MB` with HTTP 413 before the body is stored

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: approves R1 to R5.
- Platform team, `<platform team account>`: approves R1 to R5.

## Context

`example/media-store` is a Go service that stores the files users upload over HTTP. `internal/upload` handles
`POST /files` and writes each file to the object store. No setting in the service sets a size limit on an upload.

`internal/config` reads the settings from environment variables in `loadSettings`. For each integer setting, it calls
`strconv.ParseInt(value, 10, 32)` and stores the result in an `int32`. That call returns an error for a value that is
not a base-10 integer and for a value outside the `int32` range, -2147483648 to 2147483647.

The integration tests in `test/integration` run against an in-memory fake of the object store.

## Decision

We will refuse every upload to `POST /files` that is larger than a limit set in megabytes by `UPLOAD_MAX_MB`, with
HTTP 413 and before any part of it is stored. The limit defaults to 25 MB, and an invalid value stops the start.

### Terms

- **upload**: the file that a `POST /files` request carries.
- **upload size**: the number of bytes of the upload, without any framing of the request around it, such as multipart
  headers and boundaries.
- **upload limit**: the size in bytes that R1 and R2 set.
- **stops the start**: the service process exits before it serves a request. `loadSettings` meets this by returning an
  error, and `main` meets it by exiting when `loadSettings` returns one.

### Rules

#### The limit setting

- **R1** (`config`). The service takes the upload limit from the environment variable `UPLOAD_MAX_MB`, as a number of
  megabytes, and from no other setting. One megabyte is `<bytes per MB>` bytes.
- **R2** (`config`). Where `UPLOAD_MAX_MB` is absent from the environment, the upload limit is 25 megabytes.
- **R3** (`config`, `main`). Where `UPLOAD_MAX_MB` is present in the environment with a value that is not a base-10
  integer from 1 to 2147483647, the service stops the start. An empty value and a value with a sign or spaces fall
  under R3.

#### Refusing an upload

- **R4** (`upload`). The service answers a `POST /files` request whose upload size is larger than the upload limit with
  HTTP status 413, and writes no part of that upload to the object store.
- **R5** (`upload`). For each request that R4 refuses, the service writes one log entry at `info` level with the
  message `file too large: got <n> MB, limit <m> MB`. `<m>` is the value of `UPLOAD_MAX_MB`, and `<n>` is the upload
  size in megabytes, `<rounding of n>`.

### Implementation notes

Adds no requirement. Parse `UPLOAD_MAX_MB` with the same `strconv.ParseInt(value, 10, 32)` call as the other integer
settings, then check the lower bound of R3. Compute the upload limit in bytes as an `int64`, because the largest value
of `UPLOAD_MAX_MB` times one megabyte does not fit in an `int32`.

Where the request declares a length, compare it with the upload limit before reading the upload. Otherwise, read at
most one byte more than the upload limit before the first write to the object store, so that R4 holds for a request of
unknown length.

Two tests show R3 and R4: an integration test that uploads a file one byte larger than the upload limit and expects
413 and no new object in the object store, and a test that starts the service with `UPLOAD_MAX_MB=abc` and expects the
process to exit. Each joins **Confirmation** when it lands in CI.

### Justification

HTTP 413 is the status that RFC 9110 defines for a request whose content is larger than the server accepts, so a client
can tell a refused upload from other failures (R4). Refusing an upload before any part of it reaches the object store
keeps oversized files out of storage, and leaves nothing to delete afterward (R4).

A refused upload is a client error that the service handles as intended, so its log entry is `info` and not `error`
(R5). The entry carries both sizes, so an operator can tell from the log alone whether the limit is too low (R5).

An invalid `UPLOAD_MAX_MB` stops the start, so a typo cannot leave a service running with a limit that nobody chose
(R3). `UPLOAD_MAX_MB` uses the `int32` range that `loadSettings` already applies to every integer setting (R3). A
default gives an installation that sets nothing a limit (R2).

### Alternatives considered

- **A1. Fall back to the default of 25 MB when `UPLOAD_MAX_MB` is invalid.** Rejected by R3: the service would run
  with a limit the operator did not set, and only a log entry would show it.
- **A2. Stream the upload to the object store and delete the object once it passes the upload limit.** Rejected by R4:
  part of the upload is written to the object store, and a failed delete leaves it there.

## Consequences

Negative:

- After the upgrade, an installation that does not set `UPLOAD_MAX_MB` refuses every upload larger than 25 MB (R2).
  Clients that upload larger files get 413 until the operator raises the limit.
- For a request of unknown length, the service holds up to the upload limit plus one byte of each upload before it
  writes to the object store (R4). Memory or temporary disk use grows with the upload limit and with the number of
  concurrent uploads.

## Open points

- **O1.** How many bytes is one megabyte: 1000000 or 1048576? `@media-lead` decides. Affects R1, R4, and R5, and the
  size of the file in the one-byte-over test.
- **O2.** What is `<n>` in the R5 message? For a known size, the answers are rounding up, so that a file one byte over
  25 MB logs `got 26 MB`, or rounding down, so that it logs `got 25 MB`. For a request of unknown length, where the
  service stops reading one byte past the upload limit, the answers are reading and discarding the rest to count it, or
  logging a different message. A further question is whether a program reads the message, so that its exact wording is
  part of the contract, or whether only the level and the two sizes are. `@media-lead` decides. Affects R5.
- **O3.** R3 assumes that 0, a negative value, and an empty value stop the start. Another answer is that 0 turns the
  limit off. `@media-lead` decides. Affects R3 and R4.
````

### Message to the user

I wrote ADR-0001 in `docs/adr/`. The repository had no records, so I used the default location and the full template. Its status is `Proposed`. The platform team approved the decision, but three open points block acceptance:

- **O1:** Is one megabyte 1000000 bytes or 1048576? The one-byte-over test depends on the answer.
- **O2:** What is `<n>` in `file too large: got <n> MB, limit <m> MB`? This covers how it is rounded, what it is when the upload has no declared length, and whether anything parses that exact text.
- **O3:** Should `UPLOAD_MAX_MB=0`, a negative value, or an empty value stop the start? Or should 0 turn the limit off? I wrote R3 assuming they all stop the start.

Please also answer these:

1. **Platform team account:** Which GitHub account or team handle should I put for the platform team? For now it's the placeholder `<platform team account>`.
2. **Alternatives:** The notes list none, and the template needs that section. I added A1 (fall back to the default when the value is invalid) and A2 (stream to the store, then delete). Are those what the meeting actually considered, or should I replace them?
3. **Two more records:** The notes contain two decisions that have their own reasons to change, so I left them out of this record. Should I write a record for each?
   - `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before it exits. This covers all settings, not just the upload limit.
   - The integration tests in `test/integration` move from the in-memory object-store fake to a MinIO container, so they exercise a real S3 API.
4. **Reading guide:** Do you want a reading guide in `docs/adr/README.md` that maps layers (`config`, `main`, `upload`) to paths? Adding one commits the team to ending every commit message and pull request description that touches those paths with `Implements:` and `Defers:` trailers that cite rule numbers. Without a guide, records still bind once accepted, but no change owes the trailers. I need the path of `main` to map it.

The two CI tests from the meeting don't have their own rules, because they only test R3 and R4. The record recommends them under **Implementation notes**. Each one goes under **Confirmation** once it runs in CI, and an accepted record can still take that addition.
