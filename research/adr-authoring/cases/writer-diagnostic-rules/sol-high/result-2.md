### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup configuration before opening any connection

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket.

At the December 10, 2026 meeting, `@sre-oncall` reported that the Alertmanager rule `BackupRetentionLong` matches
the exact text of the retention warning.

### Goals

- **G1**. Help operators identify and correct invalid settings.
- **G2**. Prevent the job from sending S3 credentials in clear text outside the cluster.
- **G3**. Alert operators to the storage cost of keeping backups longer.

## Decision

We will check every backup setting before opening any connection. We will stop startup on invalid settings and warn
operators about long retention periods.

### Terms

- **Stop startup** means the job exits with code `2` before opening any connection. `internal/config` stops startup
  by returning an error to the job.
- **External host** means a host in the `S3_ENDPOINT` URL that falls outside `<cluster host boundary>`.

### Rules

#### Startup

- **R1** (`internal/config`, `backup job`). The job opens a connection only after every configuration setting passes
  its check.
- **R2** (`backup job`). If any configuration setting fails its check, the job stops startup.

#### Invalid settings

- **R3** (`internal/config`). If `BACKUP_SCHEDULE` is invalid under `<cron syntax>`, `internal/config` stops startup
  with an error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). If `COMPRESSION` has any value other than `gzip`, `zstd`, or `none`, `internal/config`
  stops startup with an error that names `COMPRESSION` and lists all three values.
- **R5** (`internal/config`). If `BACKUP_RETENTION_DAYS` is anything other than a whole number from 1 through 365,
  `internal/config` stops startup with an error that names `BACKUP_RETENTION_DAYS` and gives the range 1–365 days.
- **R6** (`internal/config`). If `S3_ENDPOINT` uses `http://` for an external host, `internal/config` stops startup.
  This check also applies to endpoints configured before an upgrade.

#### Startup log messages

- **R7** (`backup job`). At startup, the job logs the warning `backup retention above 90 days` when
  `BACKUP_RETENTION_DAYS` is 91–365. R5 takes precedence for values outside the accepted range.
- **R8** (`backup job`). When every configuration setting passes its check, the job logs `configuration ok`
  before opening any connection.

### Justification

The errors identify the variable to change and, for compression and retention, give operators the accepted values
(G1, R3, R4, R5).

An upload over plain HTTP can succeed even when the job sends credentials in clear text. A successful backup would
give operators no indication of the exposure (G2, R6).

Longer retention increases storage costs. The warning lets operators review that expense while the backup proceeds.
The exact wording preserves the match for `BackupRetentionLong` (G3, R7).

### Alternatives considered

- **A1. Warn at startup when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash. The meeting
  participants reported no instances of this configuration.
- **A2. Warn at startup when `S3_REGION` is empty.** The S3 client already stops startup with
  `region must not be empty`. The meeting participants reported no instances of an empty region.

## Consequences

Negative:

- After an upgrade, an installation that uses plain HTTP for an external S3 host misses backups until an operator
  changes the endpoint. This prevents the job from exposing credentials during those uploads (G2, R6).

## Open points

- **O1.** Which cron syntax does `@storage-lead` approve for R3? The options include five fields with minute
  precision and six fields with a leading seconds field.
- **O2.** How should the job classify an S3 host before connecting (R6)? `@storage-lead` must decide whether to use
  an explicit list of cluster hosts or a test based on cluster DNS names and IP ranges.
- **O3.** Does any program match `configuration ok` (R8)? `@storage-lead` must decide whether to preserve the
  exact text for a program that matches it or require only a message that reports successful checks.
````

### Message to the user

ADR-0001 is **Proposed**. Three questions for `@storage-lead` block acceptance.

- Which cron syntax should the job accept, including whether a seconds field is allowed? (ADR-0001 O1)
- How should the job identify external hosts before connecting? Should it use a list of cluster hosts, cluster DNS names and IP ranges, or another test? (ADR-0001 O2)
- Does any program match `configuration ok`? The draft preserves the exact text pending that answer. (ADR-0001 O3)

I left the compression error’s wording, quoting, escaping, and remedy line to the code because only people read them. The ADR requires the error to name the setting and list the accepted values. It preserves the retention warning verbatim because `BackupRetentionLong` matches it.

I recorded the two proposed S3 warnings as alternatives. Neither case had occurred, and the client already strips the trailing slash or stops startup on an empty region. The repository-wide `run_id` and UTC timestamp requirements already live in `AGENTS.md` and the `internal/log` test.
