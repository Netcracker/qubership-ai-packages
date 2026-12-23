### File: docs/adr/0001-configurable-upload-size-limit.md

````markdown
# Enforce a configurable upload size limit with startup validation

## Status

Proposed

## Context

The media-store service receives files through `POST /files` and stores them
in an object store. The service reads its configuration from environment
variables at startup.

## Decision

We will enforce a configurable upload size limit and validate the service
configuration before serving requests.

### Terms

- **Upload size** means the size of the uploaded file in bytes.
- **Megabyte (MB)** means 1000000 bytes.
- **Upload limit** means the maximum upload size configured by R1.

### Rules

#### Configuration

- **R1** (`config`). The configuration loader reads the upload limit in MB
  from `UPLOAD_MAX_MB`. If the variable is absent, the default is 25 MB
  (25000000 bytes). A value that is not a base-10 integer or falls outside
  the supported numeric range of the setting is invalid.
- **R2** (`config`). If any service settings are invalid, the configuration
  loader returns one error identifying every invalid setting.
- **R3** (`main`). If the configuration loader returns an error, the service
  logs that error at `error` level and exits before serving requests.

#### Upload handling

- **R4** (`upload`). When a file submitted through `POST /files` exceeds
  the upload limit, the handler returns HTTP 413 and refuses to store the
  request body.
- **R5** (`upload`). When the handler refuses an upload under R4, it logs
  the upload size and upload limit in MB at `info` level using the message
  `file too large: got <n> MB, limit <m> MB`.

### Justification

An environment variable lets operators adjust the upload limit without
rebuilding the service (R1).

Reporting all invalid settings together lets operators correct configuration
errors in one deployment attempt (R2, R3).

Enforcing the upload limit before storage prevents rejected uploads from
consuming object storage capacity (R4). Recording both sizes helps operators
diagnose rejected uploads (R5).

### Alternatives considered

The following alternatives and their trade-offs are inferred from the
decision.

- **A1. Hard-code the upload limit.** Adjusting the limit would require a code
  change (R1).
- **A2. Use the default when the configured limit is invalid.** The service
  could run with a limit different from the one the operator intended
  (R1–R3).
- **A3. Return the first configuration error.** Operators could need several
  deployment attempts to discover all invalid settings (R2).

## Consequences

Negative:

- An invalid setting can delay a deployment until the operator corrects
  the configuration (R3).

## Open points

- **O1.** The platform team must confirm whether `UPLOAD_MAX_MB` uses decimal
  megabytes (1000000 bytes, assumed in this record) or binary mebibytes
  (1048576 bytes). This affects R1, R4, and R5.
- **O2.** The platform team must confirm whether a program depends on the
  exact log message in R5 or whether the log level and reported sizes
  constitute the complete diagnostic contract.
````

### Message to the user

ADR-0001 records the upload limit, startup validation, and diagnostic requirements. The platform team has approved the decision, with `@media-lead` as its owner. The record remains `Proposed` pending two clarifications.

- Does `UPLOAD_MAX_MB` use decimal megabytes or binary mebibytes?
- Does any automated consumer depend on the exact upload rejection message?

I also propose the following.

- **Document system limits.** Record the maximum `UPLOAD_MAX_MB` value of `2147483647` on a limits page, since it derives from the existing `int32` representation.
- **Record confirmation checks.** Add the specified CI tests to the ADR's Confirmation section once they exist. The tests cover an upload one byte over the limit and startup with `UPLOAD_MAX_MB=abc`.

Would you like a separate ADR for using MinIO in object store integration tests? That decision has its own rationale of exercising a real S3 API.

Would you like to establish an ADR reading guide and corresponding agent instructions requiring applicable `Implements` and `Defers` trailers in commit messages and pull request descriptions for governed code changes?
