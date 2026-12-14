### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

### Owner

`@storage-lead`

### Participants and approvers

- `@storage-lead` owns the backup job and decides its startup configuration policy.
- `@sre-oncall` advised on startup diagnostics and alerting.

## Context

`example/pg-backup` is a Go job that dumps PostgreSQL every night and uploads the dump to an S3-compatible bucket. An upload over plain HTTP can succeed even when the request exposes credentials in clear text.

At the December 10, 2026 meeting, `@sre-oncall` reported that the S3 client strips a trailing slash from `S3_ENDPOINT` and rejects an empty `S3_REGION` with `region must not be empty`. The participants reported zero instances of either configuration.

## Decision

We will check the backup job's configuration before it connects and stop the start if a setting fails its check. The job will report the outcome of the checks and warn operators about long retention.

### Terms

- The job **stops the start** when its process exits before opening a network connection.

### Rules

#### Startup checks

- **R1** (`backup job startup`). The job opens its first network connection only after every startup configuration check passes.
- **R2** (`backup job startup`). If any startup configuration check rejects a setting, the job stops the start with exit code `2`.

#### Setting checks

- **R3** (`internal/config`). The startup configuration check rejects `BACKUP_SCHEDULE` with an error that names `BACKUP_SCHEDULE` if the value is invalid under the cron syntax used to schedule the job.
- **R4** (`internal/config`). The startup configuration check rejects any `COMPRESSION` value other than `gzip`, `zstd`, or `none`. The error names `COMPRESSION` and lists all three accepted values.
- **R5** (`internal/config`). The startup configuration check rejects `BACKUP_RETENTION_DAYS` unless it is an integer from 1 through 365. The error names `BACKUP_RETENTION_DAYS` and gives the accepted range.
- **R6** (`internal/config`). The startup configuration check rejects `S3_ENDPOINT` when its URL uses the `http` scheme and its host fails `<in-cluster host criterion>`. The same check applies to existing installations on upgrade.

#### Startup logs

- **R7** (`backup job startup`). During a start that passes the configuration checks, the job logs a warning with the exact message `backup retention above 90 days` if `BACKUP_RETENTION_DAYS` exceeds 90.
- **R8** (`backup job startup`). After every startup configuration check passes, the job logs the exact message `configuration ok` before opening its first network connection.

### Implementation notes

Adds no requirement. Use `internal/config` to return validation errors to the job's entry point, where the job can report the error and exit (R2–R6).

### Justification

Checking settings before connecting lets operators diagnose configuration errors during a PostgreSQL or S3 outage (R1, R2). Naming the setting and giving the accepted values or range where applicable tells operators what to fix (R3–R5).

Rejecting plain HTTP for external S3 hosts prevents a successful backup from concealing credential exposure (R6).

Retention above 90 days increases storage costs. Alertmanager's `BackupRetentionLong` rule matches the exact warning text, so changes to that text could suppress the alert (R7). The success message marks the point in the startup log when configuration checks have passed (R8).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash, so the warning would report a value that needs no operator action.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already reports the empty region as an error that stops the start. A warning would duplicate that diagnostic.

## Consequences

**Negative**

- An installation that uses plain HTTP for an external S3 endpoint must switch to HTTPS or use an in-cluster endpoint before it can run a backup after upgrading (R6).

## Open points

- **O1.** What local criterion identifies an in-cluster host for `S3_ENDPOINT`? `@storage-lead` decides whether to use an inventory of in-cluster S3 hosts or a test based on the cluster's service DNS names and address ranges (R6).
- **O2.** Does automation match the exact `configuration ok` message? With input from `@sre-oncall`, `@storage-lead` decides whether to keep the exact text as a contract or leave the wording to the implementation (R8).
````

### Message to the user

Two questions block acceptance of ADR-0001.

- `@storage-lead`, what should identify an in-cluster host for `S3_ENDPOINT`? Should the check use a deployment inventory or the cluster's service DNS names and address ranges?
- `@sre-oncall`, does any alert, script, or other automation match the exact `configuration ok` message? `@storage-lead` can use that answer to decide whether the exact wording belongs in the contract.

The `COMPRESSION` error's single quotes, `\t` and `\n` escaping, and remedy line belong in the implementation because people read those details. `AGENTS.md` already defines the `run_id` and UTC timestamp requirements, and `internal/log` tests both.

The two proposed S3 warnings are recorded as alternatives. The client already strips a trailing slash and reports an empty region as a startup error.
