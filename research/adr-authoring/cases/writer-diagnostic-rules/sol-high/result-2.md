### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job’s configuration before opening any connection

## Status

Proposed

## Context

`pg-backup` dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. The package
`internal/config` reads and checks the job’s settings.

At the December 10, 2026 meeting, `@sre-oncall` reported that the Alertmanager rule `BackupRetentionLong` matches
the exact text of the retention warning.

### Goals

- **G1**. Help operators identify and correct invalid settings from the startup errors.
- **G2**. Keep the job from sending credentials in clear text outside the cluster.
- **G3**. Alert operators to higher storage costs when they choose a longer retention period.

## Decision

We will check every setting before the backup job opens any connection and stop startup if a setting fails its check.
We will warn operators about long retention and log when all settings pass.

### Terms

- **Stop startup** means the job exits with code 2 before opening any connection. In `internal/config`, this means
  returning an error to the job’s entry point.
- **Host outside the cluster** means a host that fails `<cluster membership test>` for the cluster running the job.

### Rules

#### Startup

- **R1** (`internal/config`, `backup job`). The job checks every setting before opening any connection. If any
  setting fails its check, the job stops startup.

#### Invalid settings

- **R2** (`internal/config`). If `BACKUP_SCHEDULE` is an invalid cron expression, the job stops startup. The error
  names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`). If `COMPRESSION` has any value other than `gzip`, `zstd`, or `none`, the job stops
  startup. The error names `COMPRESSION` and lists all three values.
- **R4** (`internal/config`). If `BACKUP_RETENTION_DAYS` is anything other than a whole number from 1 to 365
  inclusive, the job stops startup. The error names `BACKUP_RETENTION_DAYS` and gives the range 1–365 days.
- **R5** (`internal/config`). If `S3_ENDPOINT` uses `http://` for a host outside the cluster, the job stops startup.
  The same check applies to existing configurations on upgrade.

#### Startup logs

- **R6** (`backup job`). At startup, when `BACKUP_RETENTION_DAYS` is 91–365, the job logs a warning with the exact
  message `backup retention above 90 days`. The warning alone allows startup to continue.
- **R7** (`backup job`). When every setting passes its check, the job logs `configuration ok` before opening any
  connection.

### Justification

Naming the setting lets an operator find the variable to change. Listing the allowed values or range also lets the
operator correct the value without looking up the configuration reference (G1, R2, R3, R4).

An upload over plain HTTP can succeed even when the job sends credentials in clear text. A successful backup would
give operators no indication of the exposure (G2, R5).

Longer retention raises storage costs. The warning lets operators review that cost while the job continues to back
up the database. Keeping the exact message preserves the match for `BackupRetentionLong` (G3, R6).

### Alternatives considered

- **A1. Warn at startup when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash. The meeting
  participants reported no instances of this setting, and the warning would give operators no action to take.
- **A2. Warn at startup when `S3_REGION` is empty.** The S3 client already stops startup with
  `region must not be empty`. The meeting participants reported no instances of an empty region, and a warning
  would duplicate the error.

## Consequences

Negative:

- An existing installation that uses plain HTTP for an S3 host outside the cluster misses scheduled backups after
  upgrade until the operator changes the endpoint. This prevents the job from exposing credentials (R5).

## Open points

- **O1.** How should the job determine whether the host in `S3_ENDPOINT` belongs to the cluster (R5)?
  `@storage-lead` must choose the test for `<cluster membership test>`. Should the job check the configured host
  against a list of cluster hosts or check its resolved addresses against the cluster’s network ranges?
- **O2.** Does any program match `configuration ok` (R7)? `@storage-lead` must decide whether to retain the exact
  message as a contract or let the code choose the wording. The proposal retains the exact message pending a
  check of the log consumers.
````

### Message to the user

ADR-0001 is proposed. Two questions block acceptance.

- **ADR-0001 O1** — How should `@storage-lead` define cluster membership for `S3_ENDPOINT`? Should the job check a list of cluster hosts, check resolved addresses against cluster network ranges, or use another test?
- **ADR-0001 O2** — Does any program match `configuration ok`? Should `@storage-lead` keep the exact text as a contract or leave the wording to the code?

The `COMPRESSION` rule requires the setting name and all three allowed values. The wording, quoting, escaping, and remedy line belong in the code because only people read them. `AGENTS.md` and the `internal/log` test already cover `run_id` and UTC timestamps.

I left out the two proposed S3 warnings because neither case has occurred, and the client already strips the slash or reports the empty region.

Would you like a reading guide for future changes? It would require every change to covered code to end both its commit message and pull request description with `Implements` or `Defers` trailers when it delivers or defers ADR rules.
