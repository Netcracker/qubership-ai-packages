### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup configuration before connecting to external services

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket.
The `internal/config` package reads and checks its configuration.

At the December 10, 2026 meeting, @sre-oncall reported that the S3 client strips trailing slashes from
endpoints and rejects an empty region with `region must not be empty`. Neither configuration has
occurred in practice.

The Alertmanager rule `BackupRetentionLong` matches the retention warning message exactly.

### Goals

- **G1**. Help operators identify and correct invalid settings.
- **G2**. Alert operators to configurations that increase storage costs.
- **G3**. Protect S3 credentials from exposure outside the cluster.

## Decision

We will check the backup job's configuration before establishing any connection, stop the start for
invalid settings, and report configuration errors, warnings, and successful checks.

### Terms

- **Stops the start**: the job exits before attempting any connection. The configuration package
  meets this requirement by returning an error to the job's entry point.

### Rules

#### Startup

- **R1** (`config`, `startup`). The job attempts a connection only after every configuration setting
  has passed its checks.
- **R2** (`startup`). When a configuration check stops the start, the job exits with code 2.

#### Configuration checks

- **R3** (`config`). When `BACKUP_SCHEDULE` is not a valid cron expression, the job stops the start
  and reports an error naming `BACKUP_SCHEDULE`.
- **R4** (`config`). When `COMPRESSION` has a value other than `gzip`, `zstd`, or `none`, the job stops
  the start and reports an error naming `COMPRESSION` and listing all three accepted values.
- **R5** (`config`). When `BACKUP_RETENTION_DAYS` is not a whole number between 1 and 365, inclusive,
  the job stops the start and reports an error naming the setting and permitted range.
- **R6** (`config`). When `S3_ENDPOINT` uses the `http` scheme and its host fails
  `<cluster membership test>`, the job stops the start.

#### Startup diagnostics

- **R7** (`config`, `startup`). When all configuration checks pass and `BACKUP_RETENTION_DAYS`
  exceeds 90 days, the job logs a warning with the exact message `backup retention above 90 days`.
- **R8** (`startup`). When every configuration check passes, the job logs the exact message
  `configuration ok` before attempting any connection.

### Justification

Checking the configuration before connecting avoids starting a backup with invalid settings (R1, R2).
Naming the invalid setting and its accepted values helps operators correct configuration errors
(G1, R3–R5).

An upload over plain HTTP can succeed while exposing S3 credentials in clear text. Operators may
remain unaware of the exposure (G3, R6).

Long retention periods increase storage costs. The warning alerts operators to this cost, and its
exact wording preserves compatibility with `BackupRetentionLong` (G2, R7).

The successful configuration check message identifies the point at which configuration checks
completed when an operator investigates a subsequent connection failure (R8).

### Alternatives considered

- **A1. Log a startup warning for an `S3_ENDPOINT` ending with a slash.** The S3 client removes the
  slash, and the configuration has no history of causing problems.
- **A2. Log a startup warning for an empty `S3_REGION`.** The S3 client already reports an error and
  stops the start. An additional warning would duplicate that diagnostic.

## Consequences

Negative:

- Operators using an external HTTP endpoint need an HTTPS endpoint to continue uploading backups
  outside the cluster (R6).
- Changes to the retention warning text require coordination with the Alertmanager rule (R7).

## Open points

- **O1.** Which test determines whether an S3 endpoint's host belongs to the cluster?
  @storage-lead must decide whether to use cluster DNS domains, an explicit list of cluster hosts,
  or another membership criterion (R6).
- **O2.** Does any program match `configuration ok`? @storage-lead must decide, with input from
  @sre-oncall, whether to preserve the exact message as an interface or allow its wording to change
  while retaining the successful configuration check log (R8).
````

### Message to the user

I've drafted ADR-0001 with two open points that block acceptance.

- How should the job determine whether an S3 endpoint belongs to the cluster?
- Does any program match the exact message `configuration ok`?

A few details belong elsewhere:

- The `COMPRESSION` error's wording, single quotes, escaping, and remedy line belong in the code because operators read them directly.
- The `run_id` and UTC timestamp requirements already have a home in `AGENTS.md` and a test in `internal/log`.
- The proposed trailing-slash and empty-region warnings offer little benefit given their rarity and the S3 client's existing behavior.

Would you also like an ADR reading guide that requires future code changes to declare the rules they implement or defer in commit messages and pull request descriptions?
