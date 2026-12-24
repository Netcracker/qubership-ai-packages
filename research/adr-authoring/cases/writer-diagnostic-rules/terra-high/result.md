### File: docs/adr/0001-check-backup-configuration-at-start.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database and uploads the dump to an S3-compatible bucket. Configuration is read and
checked in `internal/config`.

At the meeting on 2026-12-10, @storage-lead and @sre-oncall noted that retention above 90 days increases storage costs.
The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`.

An upload to an external S3 endpoint over plain HTTP can succeed while exposing credentials on the network.

## Decision

We will check backup configuration before the job connects and stop startup for invalid or unsafe settings. We will
also warn about long retention and report successful configuration checks.

### Terms

- **Stops startup**: the job exits with code 2 before connecting. `internal/config` meets this outcome by returning an
  error to the job.
- **External host**: a host outside the cluster, as determined by <cluster host classification>.

### Rules

#### Startup checks

- **R1** (`internal/config`, `backup job`). The job checks every setting before connecting. If a setting is invalid,
  the job stops startup.
- **R2** (`internal/config`, `backup job`). If `BACKUP_SCHEDULE` is not a valid cron expression, the job stops startup
  and reports an error that names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`, `backup job`). If `COMPRESSION` is not `gzip`, `zstd`, or `none`, the job stops startup
  and reports an error that names `COMPRESSION` and lists those three values.
- **R4** (`internal/config`, `backup job`). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the
  job stops startup and reports an error that names `BACKUP_RETENTION_DAYS` and the range 1 through 365.
- **R5** (`internal/config`, `backup job`). If `S3_ENDPOINT` uses `http://` with an external host, the job stops
  startup.

#### Startup messages

- **R6** (`backup job`). If `BACKUP_RETENTION_DAYS` is above 90 and valid, the job emits a startup warning containing
  the exact text `backup retention above 90 days`.
- **R7** (`backup job`). When every setting passes its configuration check, the job logs `configuration ok` before
  connecting.

### Justification

R6 preserves the text used by `BackupRetentionLong`. R5 prevents credentials from crossing the network in clear text
to an external host even when the upload would otherwise succeed.

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash, and no such setting was reported
  at the meeting.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already stops startup for an empty region, and no such setting
  was reported at the meeting.

## Open points

- **O1.** Which cron syntax determines whether `BACKUP_SCHEDULE` is valid: a particular cron specification or a named
  parser and version? @storage-lead decides; this affects R2.
- **O2.** How should the job distinguish an external host from a host inside the cluster for R5? @storage-lead decides
  the classification and its source.
- **O3.** Does any program match `configuration ok` exactly, or is the line only for people? @storage-lead decides
  whether R7 must preserve the exact text after the consumers are checked.
````

### Message to the user

The ADR is proposed. Its open points block acceptance: the cron syntax, the cluster host boundary, and whether a program matches `configuration ok` still need answers.

I left the exact `COMPRESSION` error formatting, escaping, and remedy wording out of the rules because the notes identify people as their readers. The rules retain the setting name and accepted values. I also left out the two proposed S3 warnings because their cases have not been observed and the client already handles them. The repository-wide `run_id` and UTC timestamp requirements remain in `AGENTS.md` and the `internal/log` test.

Should the repository adopt an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
