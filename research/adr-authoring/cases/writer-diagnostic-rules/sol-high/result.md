### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job's configuration before connecting

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database each night and uploads the dump to an S3-compatible bucket. The
Alertmanager rule `BackupRetentionLong` matches the exact text of the retention warning (R6).

### Goals

- **G1**. Help operators identify and correct the setting that stopped the job.
- **G2**. Keep S3 credentials from crossing the cluster boundary in clear text.
- **G3**. Alert operators to higher storage costs when they choose a longer retention period.

## Decision

We will check the backup job's configuration before opening any connection. The job will stop on an invalid setting
and warn operators about long retention periods.

### Terms

- **Stops startup** means the job exits with code `2` before opening any connection. In `internal/config`, stopping
  startup means returning an error to the job's entry point.
- **Host outside the cluster** means a host that fails `<cluster membership test>` for the cluster where the job runs.

### Rules

#### Startup

- **R1** (`internal/config`, `backup job`). The job checks every configuration setting before opening any connection.
  If a setting fails its check, the job stops startup.
- **R2** (`internal/config`). If `BACKUP_SCHEDULE` is invalid, the job stops startup with an error that names
  `BACKUP_SCHEDULE`. A valid value is a cron expression that the job's scheduler accepts.
- **R3** (`internal/config`). If `COMPRESSION` is anything other than `gzip`, `zstd`, or `none`, the job stops startup
  with an error that names `COMPRESSION` and lists all three values.
- **R4** (`internal/config`). If `BACKUP_RETENTION_DAYS` is anything other than a whole number from 1 through 365,
  the job stops startup with an error that names `BACKUP_RETENTION_DAYS` and gives the range 1–365 days.
- **R5** (`internal/config`). If `S3_ENDPOINT` uses `http://` and points to a host outside the cluster, the job stops
  startup.

#### Startup logs

- **R6** (`internal/config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 through 365, the job logs the
  warning `backup retention above 90 days` at startup. The warning allows startup to continue if every setting passes
  its check.
- **R7** (`backup job`). When every setting passes its check, the job logs `configuration ok` before opening any
  connection.

### Justification

An upload over HTTP to a host outside the cluster could succeed even though the job sent credentials in clear text.
The operator could miss the exposure. Stopping startup prevents it (R5, G2).

Storage costs rise as the job keeps more backups. The warning lets operators review the cost while the job runs with
the retention period they chose (R6, G3).

## Open points

- **O1.** How should the job identify a host outside the cluster for R5? `@storage-lead` decides whether to use the
  configured hostname, the addresses it resolves to, or another test. If the test uses resolved addresses,
  `@storage-lead` also decides how to classify a host with both internal and external addresses.
- **O2.** Does any program match `configuration ok`? `@storage-lead` decides whether R7 must preserve the exact text
  or whether the job can report a successful check in other words.
````

### Message to the user

ADR-0001 is **Proposed** pending two decisions from `@storage-lead`.

- How should the job identify hosts outside the cluster? If it uses resolved addresses, how should it handle a host with both internal and external addresses?
- Does any program match `configuration ok`, or can the job change the wording? The draft preserves the exact text pending confirmation.

I used the job’s scheduler to define valid cron syntax. Which cron dialect should the job accept if it differs from the scheduler’s?

The `COMPRESSION` rule covers the setting name and all three allowed values. The wording, quoting, escaping, and remedy line belong in the code because only people read them. The retention warning keeps its exact text because `BackupRetentionLong` matches it.

I left out both proposed S3 warnings. Neither case had occurred, the client strips a trailing slash, and an empty region already stops startup with `region must not be empty`. The repository’s `AGENTS.md` and the test in `internal/log` already cover run IDs and UTC timestamps.
