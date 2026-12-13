### File: docs/adr/0001-validate-backup-configuration-before-connecting.md

````markdown
# Validate backup job configuration before connecting

## Status

Proposed

### Owner

@storage-lead

### Participants and approvers

- @storage-lead owns the backup job and decides the configuration policy.
- @sre-oncall participated and identified the Alertmanager dependency.

## Context

The `pg-backup` job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. It reads and checks its settings in `internal/config`.

At the December 10, 2026 meeting, @sre-oncall reported that the S3 client strips a trailing slash from the endpoint and rejects an empty region during startup. Neither configuration had occurred in practice.

## Decision

We will check the backup job’s configuration before it connects and stop startup on configuration errors. The job will report startup errors, warn about long retention, and log successful validation before connecting.

### Terms

- A **configuration error** is a startup validation failure that the settings check returns to the backup job’s entry point.

### Rules

#### Startup

- **R1** (`startup`). The backup job opens a connection only after every configuration setting passes startup validation.
- **R2** (`startup`). The backup job exits with status `2` when startup validation returns a configuration error.

#### Settings

- **R3** (`internal/config`). If the backup scheduler rejects `BACKUP_SCHEDULE` as an invalid cron expression, startup validation returns a configuration error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). If `COMPRESSION` has a value other than `gzip`, `zstd`, or `none`, startup validation returns a configuration error that names `COMPRESSION` and lists all three accepted values.
- **R5** (`internal/config`). If `BACKUP_RETENTION_DAYS` is outside the inclusive range of 1 to 365 or is not a whole number, startup validation returns a configuration error that names `BACKUP_RETENTION_DAYS` and gives the accepted range.
- **R6** (`internal/config`). On fresh installations and upgrades, startup validation returns a configuration error if `S3_ENDPOINT` uses the `http` scheme and its host fails `<cluster host membership check>`.

#### Startup logs

- **R7** (`startup`). When startup validation accepts a `BACKUP_RETENTION_DAYS` value above 90, the backup job logs a warning with the exact message `backup retention above 90 days`.
- **R8** (`startup`). When every configuration setting passes startup validation, the backup job logs the exact message `configuration ok` before opening any connection.

### Justification

Checking configuration before connecting lets operators diagnose invalid settings even when PostgreSQL or S3 is unreachable. Exit status `2` identifies a configuration failure, and the setting names and accepted values help operators correct the input (R1–R5).

An upload over plain HTTP to a host outside the cluster can succeed while exposing S3 credentials in clear text. A successful upload gives the operator no indication of that exposure (R6).

Longer retention increases storage costs. The Alertmanager rule `BackupRetentionLong` matches the exact warning message specified by R7.

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client normalizes the endpoint, so the warning would ask the operator to correct a usable value.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already reports the empty region as an error, so a warning would duplicate the startup diagnostic.

## Consequences

### Negative

- An installation that uses plain HTTP to reach an S3 host outside the cluster needs a qualifying endpoint before its first backup after upgrading (R6).

## Open points

- **O1.** @storage-lead decides what defines cluster host membership for R6. The options are to use the deployment’s inventory of cluster hosts or to use its internal DNS names and address ranges.
- **O2.** @storage-lead confirms whether an alert, log query, or other program matches `configuration ok` in R8. The options are to keep the exact text as a contract or to require a success log with wording owned by the code.
````

### Message to the user

The ADR is proposed pending two answers from @storage-lead.

- What should the job use to determine whether an S3 endpoint host is inside the cluster? The draft lists the deployment’s host inventory and its internal DNS names and address ranges as options.
- Does an alert, log query, or other program match `configuration ok`? If operators are its only readers, can the code choose the wording?

The two proposed S3 warnings have little operator value. The client already strips a trailing slash and reports an empty region as a startup error.
