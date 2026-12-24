### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

## Context

The backup job dumps PostgreSQL and uploads the dump to an S3-compatible bucket. The configuration is read and checked in
`internal/config`.

At the 2026-12-10 meeting, @storage-lead and @sre-oncall noted that an upload over plain HTTP can succeed while exposing
credentials on the network. The Alertmanager rule `BackupRetentionLong` matches the exact text of the retention warning.
The meeting did not establish whether a program reads the successful configuration log message.

### Goals

- **G1**. Give operators enough information to correct invalid configuration.
- **G2**. Prevent unnoticed exposure of credentials outside the cluster.
- **G3**. Preserve alerting for long retention.

## Decision

We will check the backup job's configuration before connecting and stop the start for invalid settings. We will also
warn operators about long retention and log successful validation.

### Terms

- **Stops the start**: the backup job exits with code 2 before connecting. `internal/config` meets this outcome by
  returning an error that causes the job to exit.
- **Outside the cluster**: a host that does not meet `<cluster host criterion>`.

### Rules

#### Validation

- **R1** (`backup job`, `internal/config`). The backup job checks every setting before connecting to any service.
- **R2** (`internal/config`, `backup job`). When a setting is invalid, the backup job stops the start.
- **R3** (`internal/config`). When `BACKUP_SCHEDULE` is not a valid cron expression, the configuration error names
  `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). `COMPRESSION` accepts `gzip`, `zstd`, and `none`. When its value is not one of these,
  the configuration error names `COMPRESSION` and lists those three values.
- **R5** (`internal/config`). `BACKUP_RETENTION_DAYS` accepts whole numbers from 1 through 365, inclusive. When its
  value is outside that range or is not a whole number, the configuration error names `BACKUP_RETENTION_DAYS` and the
  range.
- **R6** (`internal/config`, `backup job`). When `S3_ENDPOINT` uses `http://` for a host outside the cluster, the
  backup job stops the start.

#### Startup logs

- **R7** (`backup job`). At start, when a valid `BACKUP_RETENTION_DAYS` is above 90, the backup job emits a warning
  containing the exact text `backup retention above 90 days`.
- **R8** (`backup job`). When every setting passes validation, the backup job logs `configuration ok` before
  connecting.

### Justification

R6 addresses credential exposure that a successful upload would otherwise leave unnoticed (G2). R7 preserves the text
used by the Alertmanager rule (G3).

## Consequences

Negative:

- R6 prevents use of a plain HTTP endpoint outside the cluster, even if an upload to it would succeed. This prevents
  credentials from crossing that network in clear text.

## Open points

- **O1.** What criterion identifies a host as inside the cluster for R6? @storage-lead decides; the criterion needs
  to distinguish cluster hosts from external hosts.
- **O2.** Does a program match `configuration ok`? @storage-lead decides whether R8 must preserve the exact text
  after checking its consumers.
- **O3.** Which cron syntax defines a valid `BACKUP_SCHEDULE` for R3? @storage-lead decides which syntax the job
  accepts.
````

### Message to the user

The ADR is proposed. The cluster-host criterion, cron syntax, and possible consumers of `configuration ok` need
answers before acceptance.

I left the formatting, escaping, and remedy text of the `COMPRESSION` error to the code: the ADR records the
information the error must provide. I also left out the proposed warnings for a trailing slash in `S3_ENDPOINT` and an
empty `S3_REGION`; the notes describe both cases as unused and already handled by the S3 client.

The logging requirements for `run_id` and UTC timestamps already belong to `AGENTS.md` and the `internal/log` test, so
the ADR does not repeat them.

Would you like to add an ADR reading guide? It would commit changes to covered code to include `Implements` and
`Defers` trailers in commit messages and pull request descriptions.
