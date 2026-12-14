### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

### Owner

@storage-lead

### Participants and approvers

- Job owner and decision maker, @storage-lead: approves the decision.
- SRE on call, @sre-oncall: participant.

## Context

The backup job dumps a PostgreSQL database each night and uploads the dump to an S3-compatible bucket. Configuration
errors can prevent a backup or increase storage costs. An external S3 endpoint using plain HTTP can expose credentials
even when the upload succeeds.

Alertmanager's `BackupRetentionLong` rule matches the text `backup retention above 90 days`. The meeting participants
did not know whether another program reads the job's successful configuration log line.

## Decision

We will check the backup job's configuration before connecting and stop the start for invalid settings. We will warn
about long retention and record successful configuration checks.

### Terms

- **Stops the start**: the job exits with code 2 before connecting to any service. Configuration code meets this
  outcome by returning an error to the entry point.
- **Host outside the cluster**: a host that meets `<test for a host outside the cluster>`.

### Rules

#### Configuration checks

- **R1** (`internal/config`, `job`). The job checks every setting before connecting to any service. If a setting
  fails a configuration check, the job stops the start.
- **R2** (`internal/config`, `job`). If `BACKUP_SCHEDULE` is not a valid cron expression, the job stops the start and
  reports an error naming `BACKUP_SCHEDULE`.
- **R3** (`internal/config`, `job`). If `COMPRESSION` is not `gzip`, `zstd`, or `none`, the job stops the start and
  reports an error naming `COMPRESSION` and all three allowed values.
- **R4** (`internal/config`, `job`). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the job
  stops the start and reports an error naming `BACKUP_RETENTION_DAYS` and the allowed range.
- **R5** (`internal/config`, `job`). If `S3_ENDPOINT` uses `http://` and its host is outside the cluster, the job
  stops the start.

#### Startup records

- **R6** (`internal/config`, `job`). If `BACKUP_RETENTION_DAYS` is a valid value above 90, the job emits a startup
  warning containing the exact text `backup retention above 90 days`.
- **R7** (`job`). When every setting passes its configuration check, the job logs `configuration ok` before
  connecting to any service.

### Implementation notes

Adds no requirement. Configuration checks live in `internal/config`; the entry point can translate a configuration
error into the exit status.

### Justification

Checking before connecting prevents a bad configuration from starting network operations (R1). Naming the invalid
setting and its allowed values or range helps an operator correct it (R2–R4).

Plain HTTP to an external endpoint can expose credentials without causing the upload to fail (R5). Long retention can
increase storage costs, and the warning text preserves the Alertmanager match (R6). The success record marks the
configuration check in the startup log (R7).

### Alternatives considered

- **A1. Connect before all configuration checks finish.** Rejected by R1: a bad setting could be discovered after
  network operations begin.
- **A2. Permit plain HTTP to an external S3 endpoint.** Rejected by R5: an upload could succeed while exposing
  credentials.

## Consequences

Positive:

- An operator can identify several common configuration errors before a backup attempts a connection.

Negative:

- An installation using plain HTTP for an external S3 endpoint must change its endpoint or transport before the job
  can start (R5).
- The retention warning text is coupled to the Alertmanager rule (R6).

## Open points

- **O1.** @storage-lead: Which cron syntax defines a valid `BACKUP_SCHEDULE`, including its accepted fields and
  extensions? This affects R2.
- **O2.** @storage-lead: What check distinguishes a host inside the cluster from one outside it for R5? For example,
  should it use an authoritative set of hostnames or network ranges? The boundary is not specified by the meeting
  notes.
- **O3.** @storage-lead, with @sre-oncall: Does any program match `configuration ok`? If so, which consumers depend on
  the text? If not, should R7 retain the exact text or require only a human-readable success record?
````

### Message to the user

The ADR is proposed. The cron syntax, cluster boundary, and possible consumers of `configuration ok` need decisions before acceptance.

The ADR leaves out the proposed warnings for a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION`: neither case has occurred, and the S3 client already handles each one. It also leaves the exact wording, quoting, escaping, and remedy line of the `COMPRESSION` error to the code because people, rather than programs, read those lines. The error still names the setting and allowed values.

The repository-wide `run_id` and UTC timestamp requirements remain in `AGENTS.md` and its logging test, so the ADR does not repeat them.

Would you like a reading guide alongside the ADR? It would commit changes to code under the guide’s mapped paths to end their commit messages and pull request descriptions with `Implements` and `Defers` trailers.
