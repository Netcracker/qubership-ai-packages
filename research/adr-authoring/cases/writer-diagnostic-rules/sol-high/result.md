### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup configuration before opening any connection

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. An upload
over plain HTTP can succeed even when the job sends credentials in clear text across the cluster boundary.

At the December 10, 2026 meeting, `@sre-oncall` reported that the Alertmanager rule `BackupRetentionLong` matches
the exact text of the retention warning.

### Goals

- **G1**. Help operators identify and correct invalid settings from the startup error.
- **G2**. Prevent the job from sending S3 credentials in clear text outside the cluster.
- **G3**. Alert operators to higher storage costs while allowing longer retention.

## Decision

We will check the backup configuration before opening any connection. The job will stop on invalid settings and
warn operators when a valid retention period exceeds the cost threshold.

### Terms

- **Stops startup** means the job exits with code `2` before opening any connection. A configuration check in
  `internal/config` stops startup by returning an error to the job.
- **External host** means a host that fails `<cluster membership test>` for the cluster running the job.

### Rules

#### Startup

- **R1** (`internal/config`, `backup job`). The job checks every configuration setting before opening any connection.
  If any setting fails its check, the job stops startup.
- **R2** (`backup job`). When every setting passes its check, the job logs `configuration ok` before opening any
  connection.

#### Invalid settings

- **R3** (`internal/config`). If `BACKUP_SCHEDULE` is invalid under `<cron syntax>`, the job stops startup with an
  error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). If `COMPRESSION` has any value other than `gzip`, `zstd`, or `none`, the job stops
  startup with an error that names `COMPRESSION` and lists all three accepted values.
- **R5** (`internal/config`). If `BACKUP_RETENTION_DAYS` is anything other than a whole number from 1 through 365,
  the job stops startup with an error that names `BACKUP_RETENTION_DAYS` and gives the range 1–365.
- **R6** (`internal/config`). If `S3_ENDPOINT` specifies `http://` and an external host, the job stops startup.

#### Retention warning

- **R7** (`internal/config`). At startup, when `BACKUP_RETENTION_DAYS` is a whole number from 91 through 365,
  the job logs a warning with the exact message `backup retention above 90 days` and continues startup if all
  settings pass their checks.

### Justification

Checking settings before connecting lets operators correct configuration errors before the job contacts PostgreSQL
or S3 (R1, R3, R4, R5, G1). A successful upload can conceal a credential leak, so the job must block the connection
that would expose the credentials (R6, G2).

Storage costs rise with longer retention. A warning lets operators review the cost without interrupting a backup
with a valid retention period (R7, G3).

### Alternatives considered

- **A1. Warn at startup when `S3_ENDPOINT` ends with a slash.** The meeting notes report that the S3 client strips
  the slash and that no operator had configured an endpoint with one.
- **A2. Warn at startup when `S3_REGION` is empty.** The meeting notes report that the S3 client already stops
  startup with `region must not be empty` and that no operator had left the region empty.

## Consequences

Negative:

- Changing the wording of the retention warning requires a coordinated change to `BackupRetentionLong` to preserve
  alert coverage (R7, G3).

## Open points

- **O1.** Which cron syntax defines a valid `BACKUP_SCHEDULE` for R3? `@storage-lead` must choose the syntax,
  including whether the job accepts a seconds field or named schedules.
- **O2.** How does the job determine whether the host in `S3_ENDPOINT` belongs to the cluster for R6?
  `@storage-lead` must choose a test, such as membership in a list of cluster hosts or membership of the resolved
  addresses in the cluster's network ranges.
- **O3.** Does any program match `configuration ok`? `@storage-lead` must decide whether R2 preserves the exact
  text for a program or requires only a success message for operators.
````

### Message to the user

ADR-0001 is **Proposed** pending three decisions from `@storage-lead`.

- **ADR-0001 O1** — Which cron syntax should the job accept? Does it include a seconds field or named schedules?
- **ADR-0001 O2** — How should the job identify hosts outside the cluster? Should it check a list of cluster hosts, resolved IP addresses against cluster network ranges, or another criterion?
- **ADR-0001 O3** — Does any program match `configuration ok`? If only operators read it, should the job log a success message with wording left to the implementation?

The compression error must identify `COMPRESSION` and list the accepted values. Its quoting, escaping, and remedy line stay in the code because only people read them. The retention warning keeps its exact wording because `BackupRetentionLong` matches it.

I left out the two proposed S3 warnings because neither case had occurred, the client strips the trailing slash, and an empty region already stops startup with an error. The repository’s `AGENTS.md` and the test in `internal/log` already cover `run_id` and UTC timestamps.

Would you like a reading guide in `docs/adr/README.md` and a corresponding instruction in `AGENTS.md`? That would commit the team to ending each commit message and pull request description for covered code changes with the applicable `Implements` and `Defers` trailers.
