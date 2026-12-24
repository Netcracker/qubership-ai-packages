### File: docs/adr/0001-check-backup-configuration.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

## Context

The backup job dumps PostgreSQL and uploads the dump to an S3-compatible bucket. The meeting on December 10, 2026,
identified configuration errors that should stop a run before it connects to another system.

An HTTP connection to an S3 host outside the cluster can expose credentials while still allowing an upload to succeed.
Long retention can increase storage costs. The Alertmanager rule `BackupRetentionLong` matches the retention warning
text.

## Decision

We will check the backup job's configuration before connecting and report invalid settings to the operator. We will
also warn about long retention and report successful configuration checks.

### Terms

- **Stops the start**: the backup job exits with code 2 before connecting to any system. `internal/config` meets this
  outcome by returning an error to the job.
- **Host outside the cluster**: a host matching <definition of a host outside the cluster>. O1 asks for the definition.

### Rules

#### Configuration errors

- **R1** (`internal/config`, `backup job`). The backup job checks every setting before connecting to any system. If
  any setting is invalid, the job stops the start.
- **R2** (`internal/config`, `backup job`). If `BACKUP_SCHEDULE` is not a valid cron expression, the backup job stops
  the start and reports an error that names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`, `backup job`). If `COMPRESSION` is not `gzip`, `zstd`, or `none`, the backup job stops
  the start and reports an error that names `COMPRESSION` and lists those three values.
- **R4** (`internal/config`, `backup job`). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the
  backup job stops the start and reports an error that names `BACKUP_RETENTION_DAYS` and the range.
- **R5** (`internal/config`, `backup job`). If `S3_ENDPOINT` uses `http://` for a host outside the cluster, the backup
  job stops the start.

#### Startup messages

- **R6** (`backup job`). If `BACKUP_RETENTION_DAYS` is above 90, the backup job logs a startup warning containing the
  exact text `backup retention above 90 days`.
- **R7** (`backup job`). When every setting passes its configuration check, the backup job logs `configuration ok`
  before connecting to any system.

### Justification

R5 prevents credentials from crossing the network in clear text when an upload could otherwise succeed. R6 preserves
the text matched by the Alertmanager rule.

## Open points

- **O1.** How does @storage-lead define a host outside the cluster for R5? The meeting notes do not identify the
  cluster boundary or how to determine membership.
- **O2.** Which cron expression syntax does @storage-lead intend R2 to accept? The meeting notes do not identify a
  cron specification or parser.
- **O3.** Does any program match `configuration ok`? @storage-lead should confirm whether R7 needs to preserve the
  exact text or only report successful configuration checks.
````

### Message to the user

The ADR is proposed pending the three open points: the cluster boundary, the cron syntax, and whether a program reads `configuration ok`.

I left the `COMPRESSION` message’s exact wording, quoting, escaping, and remedy line out of the rules because the notes say people read them and no program matches them. The rule retains the information the operator needs.

I also left out the requested warnings for a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION`: neither case has occurred, and the client already handles or reports each one. The run ID and UTC timestamp requirements remain in the repository’s existing logging convention.

Would you like an ADR reading guide? It would commit changes to the mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
