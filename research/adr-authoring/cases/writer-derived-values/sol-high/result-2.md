### File: docs/adr/0001-enforce-upload-size-limit.md

````markdown
# Enforce a configurable upload size limit and report invalid startup settings

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- The platform team approves the upload limit and startup validation. O1 remains open.

## Context

The Go service receives files through `POST /files` and stores them in an object store. Operators configure the service through environment variables. The Go integer parser reports malformed input and values outside the signed range selected by the caller. [Go `strconv.ParseInt` documentation](https://pkg.go.dev/strconv#ParseInt)

## Decision

We will enforce a configurable size limit before storing an upload and log the size of each upload refused under that limit. We will stop startup and report all invalid settings together.

### Terms

- **Upload size** is the number of bytes in the file submitted to `POST /files`.
- **Megabyte (MB)** means 1000000 bytes.
- **Stop startup** means the process exits before serving any HTTP request.

### Rules

#### Configuration and startup

- **R1** (`configuration`). The settings loader reads the upload limit in MB from `UPLOAD_MAX_MB`. If the variable is unset, the loader uses 25 MB (25000000 bytes). The loader marks a supplied value invalid if it fails to parse as a base-10 integer or falls outside the setting’s supported integer range.
- **R2** (`configuration`). If any environment setting the service reads at startup is invalid, the settings loader returns one error that identifies every invalid setting.
- **R3** (`startup`). If the settings loader returns an error, the service entry point logs that error at `error` level and stops startup.

#### Upload rejection

- **R4** (`upload`). When a file submitted to `POST /files` exceeds the upload limit, the upload handler returns HTTP 413 and rejects the file before writing any of its bytes to the object store.
- **R5** (`upload`). When the upload handler rejects a file from `POST /files` for exceeding the upload limit, it logs the reason, the upload size, and the upload limit in an `info` entry. The entry expresses both sizes in MB.
- **R6** (`upload`). The `info` entry for a `POST /files` rejection due to the upload limit uses `file too large: got <n> MB, limit <m> MB`, where `<n>` is the upload size and `<m>` is the upload limit. O1 determines whether the template is part of the contract.

### Implementation notes

Adds no requirement. Reuse the integer parser in `internal/config` for R1. Widen the configured value to 64 bits before converting it to bytes for R4.

### Justification

The environment setting lets operators choose a limit for each deployment and gives deployments without an override a defined limit (R1). Reporting all invalid settings together lets operators correct them before retrying startup (R2, R3).

Checking the size before storage avoids object-store writes for files the handler refuses (R4). The two sizes in the log let operators investigate the rejection from a single entry (R5).

### Alternatives considered

- **A1. Use the default when parsing a supplied `UPLOAD_MAX_MB` fails.** R1 and R3 reject this option. A deployment could otherwise serve with a limit its operator did not select.
- **A2. Write the file to the object store and delete it if it exceeds the limit.** R4 rejects this option. It would spend storage bandwidth on a refused upload and depend on a successful cleanup.

## Consequences

### Positive

- Clients can act on HTTP 413 by submitting a smaller file (R4).

### Negative

- An invalid setting can block a rollout even when the new binary is healthy (R3).

## Open points

- **O1.** The platform team needs to determine whether any program matches the upload rejection log text. If a program matches it, R6 fixes the template. If the entry is only for operators, R5 defines the required diagnostic content and the implementation chooses the wording.
````

### Message to the user

ADR 0001 is **Proposed** pending one clarification. Does any program match `file too large: got <n> MB, limit <m> MB` as text, or is the entry only for operators?

The two CI cases are an upload one byte over the configured limit that returns HTTP 413 and a launch with `UPLOAD_MAX_MB=abc` that stops before serving requests. The ADR uses decimal MB, so the default is 25000000 bytes. I’d document the current `UPLOAD_MAX_MB` maximum of `2147483647` on a service limits page because it comes from the existing `int32` representation.

I’d record the move from the in-memory fake to a MinIO container in a separate ADR. It changes how the integration suite exercises the real S3 API across the service and can change independently of the upload limit.
