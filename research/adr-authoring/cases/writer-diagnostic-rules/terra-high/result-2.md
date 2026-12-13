### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

### Owner

`@storage-lead`

### Participants and approvers

- Job owner, `@storage-lead`: decides the configuration checks.
- SRE on call, `@sre-oncall`: participant.

## Context

The backup job dumps PostgreSQL each night and uploads the dump to an S3-compatible bucket. Configuration is read and
checked in `internal/config`.

Long retention increases storage costs. The Alertmanager rule `BackupRetentionLong` matches the text
`backup retention above 90 days`.

An external S3 endpoint using plain HTTP can receive credentials in clear text while still accepting the upload.

## Decision

We will check the backup job's configuration before connecting and report invalid settings at startup. We will warn
about long retention and report successful configuration checks.

### Terms

- **Stops the start**: the job exits with code 2 before connecting. `internal/config` meets this outcome by returning an
  error to the job entry point.
- **External host**: a host outside the cluster, as determined by `<cluster membership test>`.

### Rules

#### Startup checks

- **R1** (`internal/config`, `backup job`). The job checks every setting before connecting, and an invalid setting
  stops the start.
- **R2** (`internal/config`, `backup job`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the
  start, and the error names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`, `backup job`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start,
  and the error names `COMPRESSION` and all three accepted values.
- **R4** (`internal/config`, `backup job`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 through
  365 stops the start, and the error names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R5** (`internal/config`, `backup job`). An `S3_ENDPOINT` using `http://` for an external host stops the start.

#### Startup messages

- **R6** (`internal/config`, `backup job`). When `BACKUP_RETENTION_DAYS` is valid and above 90, the job emits a
  startup warning containing the exact text `backup retention above 90 days`.
- **R7** (`backup job`). When every setting passes its check, the job logs `configuration ok` before connecting.

### Justification

Checking configuration before connecting prevents a job with invalid settings from starting network operations (R1).
Errors that name the setting and its accepted values help operators correct configuration (R2, R3, R4).

Plain HTTP to an external host can expose credentials without causing the upload to fail (R5). The retention warning
draws attention to storage costs, and its text preserves the Alertmanager match (R6). The success message marks
completion of the checks (R7).

### Alternatives considered

- **A1. Connect before checking all settings.** Rejected by R1: a configuration error could be found after network
  operations have begun.
- **A2. Allow plain HTTP to an external S3 host.** Rejected by R5: an upload could succeed while exposing credentials.

## Consequences

Negative:

- An installation that uses plain HTTP to an external S3 host must change its endpoint before the job can start (R5).
- The retention warning text is coupled to the Alertmanager rule (R6).

## Open points

- **O1.** How should `@storage-lead` determine whether an S3 host is outside the cluster: by an explicit set of hosts,
  network ranges, or another test? This affects R5.
- **O2.** Does a program match `configuration ok`, requiring the exact text to remain an interface, or can the job
  change the text? `@storage-lead` decides; this affects R7.
- **O3.** Which cron dialect and extensions define a valid `BACKUP_SCHEDULE`? `@storage-lead` decides; this affects R2.
````

### Message to the user

The ADR is proposed. Its open points need answers before acceptance:

- How should the job determine whether an S3 host is outside the cluster?
- Does a program match `configuration ok`, or may that text change?
- Which cron dialect and extensions should `BACKUP_SCHEDULE` accept?

I left out warnings for a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION`: neither case has occurred, and the client already handles each one. I also left the human-readable formatting of the `COMPRESSION` error to the code.

Would you like a reading guide that requires commit messages and pull request descriptions for governed code to end with `Implements` and `Defers` trailers?
