### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before opening connections

## Status

Proposed

### Owner

`@storage-lead`

### Participants and approvers

- `@storage-lead` owns the backup job and decides this ADR.
- `@sre-oncall` participated as the SRE on call.

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket.

The December 10, 2026 meeting notes record that the S3 client strips a trailing slash from `S3_ENDPOINT` and rejects an empty `S3_REGION` with `region must not be empty`. The participants reported no instances of either configuration.

## Decision

We will check the backup job’s configuration before opening connections and report the outcome at startup.

### Terms

- A **valid cron expression** uses syntax accepted by the scheduler that uses `BACKUP_SCHEDULE`.
- **Stop the start** means the job exits before opening a connection. A check in `internal/config` stops the start by returning an error to the job’s entry point.
- A **host outside the cluster** is an endpoint host that the membership test in R7 classifies as external to the cluster running the backup job.

### Rules

#### Startup checks

- **R1** (`internal/config`, `job entry point`). The backup job opens a connection only after every configuration setting passes its startup check.
- **R2** (`job entry point`). When a configuration check returns an error, the backup job stops the start with exit code `2`.

#### Setting validation

- **R3** (`internal/config`). If `BACKUP_SCHEDULE` is invalid as a cron expression, the configuration check stops the start with an error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). If `COMPRESSION` has a value outside the allowed set of `gzip`, `zstd`, and `none`, the configuration check stops the start with an error that names `COMPRESSION` and lists all three allowed values.
- **R5** (`internal/config`). `BACKUP_RETENTION_DAYS` accepts whole numbers from 1 to 365, inclusive. For any other value, the configuration check stops the start with an error that names `BACKUP_RETENTION_DAYS` and gives the allowed range.
- **R6** (`internal/config`). When `BACKUP_RETENTION_DAYS` is valid under R5 and exceeds 90, the backup job logs a startup warning with the exact message `backup retention above 90 days`.
- **R7** (`internal/config`). If `S3_ENDPOINT` uses `http://` and `<cluster host membership test>` identifies its host as outside the cluster, the configuration check stops the start. The check also applies to endpoint values configured before an upgrade.

#### Successful startup

- **R8** (`job entry point`). When every configuration setting passes its startup check, the backup job logs `configuration ok` before opening any connection.

### Justification

Checking configuration first keeps a configuration error from triggering a connection. Exit code `2` gives the caller a consistent result for a configuration failure (R1, R2).

Naming the invalid setting directs the operator to the value to fix. Listing allowed values or bounds gives the operator enough information to correct compression and retention settings (R3–R5).

Longer retention raises storage costs. Alertmanager’s `BackupRetentionLong` rule matches the warning text exactly (R6).

An upload to an external S3 host over HTTP can succeed while exposing credentials in clear text. Checking the endpoint at startup prevents that exposure before a connection opens (R7).

The success log marks the point at which configuration checks passed, before the job attempts a connection (R8).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash, so the warning would report a value that requires no operator action.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already stops the start with an error that identifies the empty region. A warning would duplicate that diagnostic.

## Consequences

**Negative**

- Operators with existing external HTTP endpoints need to enable HTTPS or move the endpoint into the cluster before backups can resume after an upgrade (R7).

## Open points

- **O1.** Which test should classify S3 hosts for R7? `@storage-lead` decides whether to use an authoritative deployment inventory or an explicit list of in-cluster S3 hosts, including how the test handles IP addresses.
- **O2.** Does any program match `configuration ok`? `@storage-lead` decides whether R8 must preserve the exact text for an automated consumer or can leave the wording to the implementation.
````

### Message to the user

ADR 0001 is Proposed pending two decisions from `@storage-lead`.

- Which source should identify in-cluster S3 hosts, an authoritative deployment inventory or an explicit list of in-cluster S3 hosts? How should it handle IP addresses?
- Does any program match `configuration ok`, or can the implementation choose the wording of the success log?

The proposed S3 warnings would add little. The client strips the trailing slash and already reports an empty region as a startup error. The compression diagnostic’s quoting, escaping, and remedy line serve operators. The repository-wide `run_id` and UTC timestamp requirements are documented in `AGENTS.md` and tested in `internal/log`.
