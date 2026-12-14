### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before opening a network connection

## Status

Proposed

### Owner

@storage-lead

### Participants and approvers

- @storage-lead owns the backup job and decides the startup configuration rules.
- @sre-oncall participated and identified the Alertmanager dependency on the retention warning.

## Context

The job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket.

The December 10, 2026 meeting notes record that the S3 client strips a trailing slash from the endpoint and rejects an empty region with `region must not be empty`. The notes report no use of either configuration.

## Decision

We will check the backup job’s configuration before connecting and stop startup when a setting fails its check. At startup, the job will report configuration errors, warn about long retention, and log when the configuration passes.

### Terms

- An **external host** is a host that fails `<cluster membership test>` for the cluster running the backup job.

### Rules

#### Startup

- **R1** (`backup job startup`). The backup job opens a network connection only after every setting it reads at startup passes its configuration check.
- **R2** (`backup job startup`). When a startup configuration check returns an error, the backup job exits with status `2`.

#### Settings

- **R3** (`internal/config`). `BACKUP_SCHEDULE` accepts cron expressions valid for the scheduler that uses the setting. For an invalid expression, `internal/config` returns an error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). `COMPRESSION` accepts `gzip`, `zstd`, and `none`. For any other value, `internal/config` returns an error that names `COMPRESSION` and lists all three allowed values.
- **R5** (`internal/config`). `BACKUP_RETENTION_DAYS` accepts whole numbers from 1 through 365. For any other value, `internal/config` returns an error that names `BACKUP_RETENTION_DAYS` and gives the allowed range.
- **R6** (`internal/config`). When `S3_ENDPOINT` uses the `http` scheme and names an external host, `internal/config` returns a configuration error. The check also applies to existing configurations on upgrade.

#### Startup logs

- **R7** (`backup job startup`). When the configuration passes its startup checks and `BACKUP_RETENTION_DAYS` exceeds 90, the backup job logs a warning with the exact message `backup retention above 90 days`.
- **R8** (`backup job startup`). When every setting passes its configuration check, the backup job logs `configuration ok` before opening any network connection.

### Justification

The job can report configuration errors even when PostgreSQL or the bucket is unreachable. The exit status identifies a configuration failure, and the error gives operators the setting and, where specified, the values they can use (R1–R5).

An S3 upload over plain HTTP can succeed while sending credentials across the network in clear text. A successful upload gives operators no indication that the credentials were exposed (R6).

Longer retention increases storage costs. The Alertmanager rule `BackupRetentionLong` matches the exact warning text (R7). The success log records that configuration checks passed even if a later connection fails (R8).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client already normalizes the endpoint.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already reports the empty region as a startup error.

## Consequences

### Negative

- An existing deployment that uses plain HTTP for an external S3 endpoint will miss scheduled backups after upgrading until its endpoint configuration passes R6.
- Changing the retention warning text requires a coordinated change to `BackupRetentionLong` (R7).

## Open points

- **O1.** @storage-lead needs to define how the job identifies hosts inside its cluster (R6). Options include an allowlist of in-cluster hosts or a check based on cluster DNS names and IP ranges.
- **O2.** @storage-lead needs to confirm whether automation matches `configuration ok` (R8). If a consumer matches it, keep the exact text as part of the contract. If there is no such consumer, require a success log before connecting and leave its wording to the implementation.
````

### Message to the user

The ADR is **Proposed** pending two decisions from @storage-lead.

- How should the job identify hosts inside its cluster for the plain-HTTP check?
- Does any automation match `configuration ok`? If so, which consumer depends on the exact text?

The two proposed S3 warnings are recorded as alternatives. The client already strips a trailing slash and reports an empty region as an error, and the meeting notes record no use of either configuration. `AGENTS.md` and the `internal/log` test already cover run IDs and UTC timestamps.
