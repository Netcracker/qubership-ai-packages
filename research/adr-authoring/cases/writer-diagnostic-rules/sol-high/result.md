### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before opening network connections

## Status

Proposed

### Owner

@storage-lead

### Participants and approvers

- @storage-lead owns the backup job and decides the startup configuration policy.
- @sre-oncall participated and identified the alert that depends on the retention warning.

## Context

The Go backup job dumps a PostgreSQL database nightly and uploads the dump to an S3-compatible bucket.

The December 10, 2026 meeting notes record that the S3 client strips a trailing slash from `S3_ENDPOINT` and reports a startup error when `S3_REGION` is empty. The participants reported no deployments with either configuration.

## Decision

We will check the backup job’s configuration before it connects to any service. We will stop the start when a check fails and report configuration results at startup.

### Terms

- The backup job **stops the start** when its process exits before opening a network connection. Within `internal/config`, a returned configuration error signals that outcome to the job’s entry point.
- A **host outside the cluster** is a hostname or IP address in `S3_ENDPOINT` that fails `<cluster host membership test>` for the cluster where the job runs.

### Rules

#### Startup

- **R1** (`configuration`, `job startup`). The backup job opens its first network connection only after every startup configuration setting passes its check. If any check fails, the job stops the start with exit code `2`.

#### Setting checks

- **R2** (`configuration`, `job startup`). If `BACKUP_SCHEDULE` is invalid under the scheduler’s cron syntax, the backup job stops the start and reports an error that names `BACKUP_SCHEDULE`.
- **R3** (`configuration`, `job startup`). If `COMPRESSION` contains any value other than `gzip`, `zstd`, or `none`, the backup job stops the start. The error names `COMPRESSION` and lists all three accepted values.
- **R4** (`configuration`, `job startup`). If `BACKUP_RETENTION_DAYS` is anything other than a whole number from 1 to 365 inclusive, the backup job stops the start. The error names `BACKUP_RETENTION_DAYS` and gives the accepted range.
- **R5** (`configuration`, `job startup`). If `S3_ENDPOINT` uses `http://` and specifies a host outside the cluster, the backup job stops the start. This applies to existing configurations on the first start after an upgrade as well.

#### Startup logs

- **R6** (`job startup`). If `BACKUP_RETENTION_DAYS` passes the check in R4 and exceeds 90 days, the backup job logs the exact message `backup retention above 90 days` at warning level during startup.
- **R7** (`job startup`). After every startup configuration check passes, the backup job logs the exact message `configuration ok` before opening its first network connection.

### Implementation notes

Adds no requirement. Reuse `internal/config` for the setting checks and return failures to the job’s entry point for reporting and exit handling (R1–R5).

### Justification

Checking settings before connecting confines configuration failures to startup. Naming each rejected setting and giving its accepted values where applicable helps operators correct the configuration (R1–R4).

An upload over plain HTTP can succeed while sending credentials in clear text. The upload result alone would give operators no indication of the exposure (R5).

Longer retention increases storage costs. The Alertmanager rule `BackupRetentionLong` matches the warning text exactly (R6).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The client strips the slash, so the warning would give operators no corrective action.
- **A2. Warn when `S3_REGION` is empty.** The client’s startup error already reports the problem.
- **A3. Warn and proceed when `S3_ENDPOINT` uses plain HTTP outside the cluster.** R5 rejects this option because the job would still send credentials in clear text.

## Consequences

### Negative

- An existing installation that uses plain HTTP for an S3 host outside the cluster needs an HTTPS endpoint to keep using that host after upgrading (R5).

## Open points

- **O1.** @storage-lead needs to choose the membership test for R5. Options include checking an authoritative inventory of cluster services or using a repository-maintained list of confirmed in-cluster hosts.
- **O2.** @storage-lead needs to determine whether automation matches `configuration ok` in R7. If it does, the exact text is part of the contract. Otherwise, R7 can require the success log and leave its wording to the code.
````

### Message to the user

ADR 0001 is **Proposed** pending two decisions from @storage-lead.

- What should the job use to determine whether an S3 endpoint host is inside the cluster?
- Does any alert, log query, or other automation match `configuration ok`? The draft preserves the exact text pending confirmation.

I omitted the two suggested S3 warnings because the client strips trailing slashes from `S3_ENDPOINT` and already reports an error for an empty `S3_REGION`. The `COMPRESSION` diagnostic rule captures what operators need to identify and fix the setting. Its quoting, escaping, and remedy wording belong in the code. The repository’s `AGENTS.md` and `internal/log` test already cover `run_id` and UTC timestamps.
