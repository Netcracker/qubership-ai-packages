### File: docs/adr/0001-validate-backup-configuration.md

````markdown
# Validate the backup job's configuration before connecting

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump
to an S3-compatible bucket.

At the December 10, 2026, meeting, @storage-lead and @sre-oncall discussed
how the job handles configuration errors and warnings.

The Alertmanager rule `BackupRetentionLong` matches the text
`backup retention above 90 days`.

According to the meeting notes, the S3 client strips trailing slashes from
endpoints and rejects an empty region with `region must not be empty`.

### Goals

- **G1**. Help operators identify and correct invalid settings.
- **G2**. Alert operators to retention settings that increase storage costs.
- **G3**. Prevent the transmission of credentials in clear text outside the
  cluster.

## Decision

We will validate the backup job's configuration before connecting and report
configuration errors, warnings, and successful validation at startup.

### Terms

- **Stop the start**: the job exits before opening any network connection.
  Within `internal/config`, this means returning a validation error to the
  job's entry point.
- **Valid cron expression**: an expression accepted by the scheduler's cron
  parser.
- **Host outside the cluster**: a host that fails the
  `<cluster membership test>` (O1).

### Rules

#### Startup validation

- **R1** (`internal/config`, `job startup`). The job completes validation of
  every configuration setting successfully before opening any network
  connection.
- **R2** (`job startup`). If any configuration setting fails validation, the
  job stops the start with exit code 2.

#### Setting validation

- **R3** (`internal/config`). If `BACKUP_SCHEDULE` is an invalid cron
  expression, validation fails with an error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). If `COMPRESSION` has a value other than `gzip`,
  `zstd`, or `none`, validation fails with an error that names `COMPRESSION`
  and lists all three accepted values.
- **R5** (`internal/config`). If `BACKUP_RETENTION_DAYS` is outside the range
  of whole numbers from 1 to 365 inclusive, validation fails with an error
  that names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R6** (`internal/config`). If `S3_ENDPOINT` uses `http://` with a host
  outside the cluster, validation fails.

#### Startup diagnostics

- **R7** (`internal/config`, `job startup`). At startup, the job logs a
  warning with the exact message `backup retention above 90 days` when
  `BACKUP_RETENTION_DAYS` has a valid value above 90.
- **R8** (`job startup`). When every configuration setting passes validation,
  the job logs `configuration ok` before opening any network connection.

### Justification

Checking settings before connecting and reporting errors with a consistent
exit code helps operators diagnose startup failures (R1, R2, G1).
Identifying the offending settings and their accepted values helps operators
correct the configuration (R3–R5, G1).

Storage costs increase with longer retention periods. The warning alerts
operators to this cost, and preserving its exact text preserves the existing
Alertmanager integration (R7, G2).

An upload over plain HTTP to a host outside the cluster could succeed while
exposing credentials in clear text. Rejecting the endpoint prevents this
otherwise undetected exposure (R6, G3).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client strips
  the slash, and operators have never configured an endpoint with one.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already reports an
  error and stops the start. Operators have never configured an empty region.

## Consequences

Positive:

- Operators can distinguish configuration failures from failures when
  connecting to PostgreSQL or S3.

Negative:

- An installation using an external HTTP endpoint loses its ability to run
  backups until its endpoint configuration satisfies R6. This prevents
  exposure of its credentials.

## Open points

- **O1.** How should the job determine whether an S3 endpoint host is inside
  the cluster? @storage-lead must decide between an explicit inventory of
  cluster hosts, a network-based membership test, or another deployment
  criterion (R6).
- **O2.** Does any program depend on the exact message `configuration ok`?
  @storage-lead must confirm whether to preserve the literal text as a
  contract or leave the wording to the implementation (R8).
````

### Message to the user

The ADR is proposed pending two decisions from @storage-lead.

- How should the job determine whether an S3 endpoint host is outside the cluster?
- Does any monitoring rule or other program depend on the exact text `configuration ok`?

I omitted three details from the numbered requirements.

- **Compression error formatting.** The single quotes, `\t` and `\n` escaping, and remedy wording are implementation details of a human-readable diagnostic.
- **Run IDs and UTC timestamps.** `AGENTS.md` already establishes these requirements, and `internal/log` tests them.
- **Additional S3 warnings.** The client already handles both cases, and neither has occurred.

Would you also like an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to the governed code?
