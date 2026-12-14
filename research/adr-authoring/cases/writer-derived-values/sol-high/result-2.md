### File: docs/adr/0001-enforce-a-configurable-upload-size-limit.md

````markdown
# Enforce a configurable upload size limit before storing files

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- The platform team approves the upload size limit decision.

## Context

`example/media-store` stores files submitted over HTTP in an object store. The upload handler serves `POST /files`, and the configuration loader reads environment variables at startup.

## Decision

We will enforce a configurable size limit on `POST /files` before storing the upload. The service will report uploads it rejects for exceeding the limit and stop startup when the limit setting is invalid.

### Terms

- **Upload size** means the number of bytes in the file submitted to `POST /files`.

### Rules

#### Startup configuration

- **R1** (`config`). The configuration loader reads the upload size limit from `UPLOAD_MAX_MB` in whole megabytes, with `<bytes per MB>` bytes per megabyte. When `UPLOAD_MAX_MB` is unset, the loader uses 25 MB.
- **R2** (`config`, `startup`). When `UPLOAD_MAX_MB` has invalid integer syntax or falls outside its supported integer range, the configuration loader returns an error that identifies `UPLOAD_MAX_MB`. The service exits before serving requests.

#### Upload handling

- **R3** (`upload`). When the upload size for `POST /files` exceeds the configured limit, the upload handler returns HTTP 413 and discards the body before any of it reaches the object store.
- **R4** (`upload`). When `POST /files` rejects an upload for exceeding the limit, the upload handler logs `file too large: got <n> MB, limit <m> MB` at `info` level. `<n>` is the upload size in megabytes, and `<m>` is the configured limit in megabytes.

### Implementation notes

Adds no requirement. Use `int64` arithmetic to convert the configured limit to bytes for the comparison in R3.

### Justification

An environment variable lets operators set the limit for each deployment (R1). Exiting at startup makes a configuration error visible before the service accepts traffic (R2).

Refusing the request before storage protects object storage capacity and gives the client a status it can act on (R3). Logging both sizes at `info` helps operators diagnose expected client rejections (R4).

### Alternatives considered

- **A1. Hard-code the limit in the upload handler.** R1 rules this out. Changing a deployment's limit would require rebuilding the service.
- **A2. Store the upload and delete it when it exceeds the limit.** R3 rules this out. An oversized upload would still consume object store bandwidth.

## Consequences

Negative:

- Uploads without a declared size can require temporary buffering before the handler can write to object storage (R3).

## Open points

- **O1.** The platform team needs to confirm whether the setting uses decimal megabytes (1000000 bytes) or binary mebibytes (1048576 bytes). The answer affects R1, R3, and R4.
- **O2.** The platform team needs to confirm whether a program matches the exact log text or whether the level and reported sizes are the contract. The draft assumes an exact match for R4 until that is settled.
````

### Message to the user

The platform team approved the upload limit decision. The ADR stays **Proposed** pending two details.

- Should `UPLOAD_MAX_MB` use 1000000 or 1048576 bytes per unit?
- Does a program match the exact upload rejection log text, or are the `info` level and both sizes the contract?

The planned CI checks verify that an upload one byte over the limit gets HTTP 413 and that the service exits before serving requests with `UPLOAD_MAX_MB=abc`.

I propose two separate ADRs for the other decisions in the notes. One would cover `loadSettings` collecting every invalid setting into one error and `main` logging it at `error` before exiting. The other would cover replacing the in-memory fake in `test/integration` with a MinIO container to exercise the S3 API.

I also propose documenting `2147483647` on a service limits page as the current maximum value of `UPLOAD_MAX_MB` under signed 32-bit parsing.

Do you want an ADR reading guide that requires `Implements` and `Defers` trailers, as applicable, at the end of commit messages and pull request descriptions for changes governed by an ADR?
