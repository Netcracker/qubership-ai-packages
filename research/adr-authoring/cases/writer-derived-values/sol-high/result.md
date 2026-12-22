### File: docs/adr/0001-limit-upload-size.md

````markdown
# Enforce a configurable upload size limit before storage

## Status

Proposed

## Context

The media-store service accepts files over HTTP and stores them in an object store. Operators configure the service through environment variables.

## Decision

We will enforce a configurable upload size limit before storing files and validate the limit during startup.

### Terms

- **Upload size**: the size in bytes of the file submitted through `POST /files`.
- **MB**: 1000000 bytes.
- **Stops startup**: the service process exits before serving any requests. The configuration loader meets this requirement by returning an error.

### Rules

#### Configuration

- **R1** (`config`). The configuration loader reads the upload limit in MB from `UPLOAD_MAX_MB`. If the variable is unset, the default is 25 MB (25000000 bytes).
- **R2** (`config`, `startup`). If `UPLOAD_MAX_MB` is set, the configuration loader accepts a decimal integer within the setting's representable range. For any other value, the service stops startup.

#### Uploads

- **R3** (`upload`). When the upload size exceeds the configured limit, the `POST /files` handler refuses the upload with HTTP 413 before writing any of its body to the object store.
- **R4** (`upload`). When the handler refuses an upload because its size exceeds the configured limit, it logs the reason, the upload size, and the configured limit in MB at `info` level.

### Implementation notes

Adds no requirement. Use an integer type wide enough to represent the configured limit in bytes when converting the value from MB (R1, R3).

### Justification

An environment variable allows operators to adjust the limit without rebuilding the service (R1). Stopping startup on invalid configuration prevents the service from applying an unintended limit (R2).

Refusing oversized uploads before storage avoids unnecessary use of object store capacity (R3). Recording both sizes helps operators investigate refused uploads (R4).

### Alternatives considered

The following alternatives illustrate the trade-offs of the chosen design.

- **A1. Hardcode the upload size limit.** Changing the limit would require a code change and a new build (R1).
- **A2. Use the default when the configured limit is invalid.** An operator could deploy the service with an unintended limit (R2).
- **A3. Store the file before checking its size.** Oversized uploads would consume object store capacity (R3).

## Consequences

Negative:

- An invalid upload limit makes the service unavailable until an operator corrects its configuration. This prevents the service from running with an unintended limit (R2).

## Open points

- **O1.** Does the platform team intend MB to mean 1000000 bytes or 1048576 bytes? The draft assumes 1000000 bytes (R1, R3, R4).
- **O2.** Should the platform team accept zero and negative limits, require a nonnegative limit, or require a positive limit? The draft assumes that every representable integer is valid (R2).
````

### Message to the user

ADR-0001 remains `Proposed` pending clarification of the MB conversion and the minimum valid limit. The platform team has approved the decision, and `@media-lead` is its owner.

I have the following questions and proposals.

- Should MB mean 1000000 or 1048576 bytes?
- Should zero and negative limits be valid?
- Can I record configuration error aggregation and startup logging in a separate ADR? That decision applies to every invalid setting.
- Can I record the migration from the in-memory object store fake to MinIO in a separate ADR? It governs the integration test infrastructure.
- Can I add a system limits page documenting the `int32` maximum of `2147483647` for `UPLOAD_MAX_MB`?
- Can I add an ADR reading guide and agent instructions? This would require changes to governed code to include applicable `Implements` and `Defers` trailers in commit messages and pull request descriptions.

The exact log message `file too large: got <n> MB, limit <m> MB` belongs in the implementation. ADR-0001 R4 specifies its severity and required diagnostic information.

Once the requested CI tests exist, their names belong under **Confirmation**.

- **R2**. Starting with `UPLOAD_MAX_MB=abc` stops startup.
- **R3**. Uploading a file one byte over the configured limit returns HTTP 413.
