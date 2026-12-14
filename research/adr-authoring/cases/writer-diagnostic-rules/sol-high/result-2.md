### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

### Owner

`@storage-lead`

### Participants and approvers

- `@storage-lead` owns the backup job and decides the startup configuration policy.
- `@sre-oncall` advises on startup diagnostics and alert compatibility.

## Context

`pg-backup` dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. It reads and checks its settings in `internal/config`.

The December 10, 2026 meeting notes record two S3 client behaviors. The client strips a trailing slash from `S3_ENDPOINT` and rejects an empty `S3_REGION` with `region must not be empty`. The participants had seen neither input in use.

## Decision

We will check the backup job's configuration before it connects and stop startup if a setting fails validation. On successful validation, the job will log the result and warn operators about long retention.

### Terms

- A **valid cron expression** is an expression accepted by the cron parser used to schedule backups.
- The job **stops startup** when its process exits before opening a connection.
- An **out-of-cluster host** is a host in the parsed `S3_ENDPOINT` URL that fails `<cluster host membership test>`.

### Rules

#### Startup

- **R1** (`startup`). The backup job opens a connection only after every configuration setting has passed startup validation.
- **R2** (`startup`). If any configuration setting fails startup validation, the backup job stops startup with exit code `2`.

#### Setting validation

- **R3** (`internal/config`). If `BACKUP_SCHEDULE` is invalid as a cron expression, `internal/config` returns a validation error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). If `COMPRESSION` has a value other than `gzip`, `zstd`, or `none`, `internal/config` returns a validation error that names `COMPRESSION` and lists the three accepted values.
- **R5** (`internal/config`). If `BACKUP_RETENTION_DAYS` is anything other than a whole number from 1 through 365, `internal/config` returns a validation error that names `BACKUP_RETENTION_DAYS` and gives the accepted range.
- **R6** (`internal/config`). On every start, including the first after an upgrade, `internal/config` returns a validation error if `S3_ENDPOINT` uses the `http` scheme and names an out-of-cluster host.

#### Startup logs

- **R7** (`startup`). When configuration validation succeeds, the backup job emits a startup warning if `BACKUP_RETENTION_DAYS` exceeds 90. The exact warning message is `backup retention above 90 days`.
- **R8** (`startup`). When every configuration setting passes validation, the backup job logs the exact message `configuration ok` before opening its first connection.

### Justification

Checking configuration before opening connections keeps invalid settings from reaching PostgreSQL or S3 and gives callers a consistent exit status for configuration failures (R1, R2). Naming the setting and giving the accepted values or range where applicable helps operators correct the input (R3–R5).

Plain HTTP exposes S3 authentication data in transit. An upload can still succeed and leave the exposure unnoticed (R6).

Longer retention raises storage costs. The Alertmanager rule `BackupRetentionLong` matches the warning text exactly (R7). Keeping the success message protects any automation that matches it while its use is being confirmed (R8, O2).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash, so the operator has nothing to correct.
- **A2. Warn when `S3_REGION` is empty.** The S3 client already reports the configuration error and stops startup.

## Consequences

### Negative

- Existing deployments that use HTTP for an out-of-cluster S3 endpoint must change `S3_ENDPOINT` before they can start after upgrading (R6).

## Open points

- **O1.** `@storage-lead` needs to define the cluster membership test for R6. Options include using the deployment's inventory of in-cluster endpoints or using its cluster DNS suffixes and address ranges.
- **O2.** `@storage-lead` needs to confirm whether automation matches `configuration ok` (R8). Keep the exact text if automation depends on it. If people are the only readers, specify the success log and leave its wording to the implementation.
````

### Message to the user

ADR 0001 is proposed pending two decisions from `@storage-lead`.

- Which deployment source should define whether an `S3_ENDPOINT` host is inside the cluster?
- Does any automation match `configuration ok`? The draft preserves the exact text pending that answer.

The `COMPRESSION` error’s wording, single quotes, tab and newline escaping, and remedy line are implementation details for a diagnostic read by people. The `run_id` and UTC timestamp requirements already live in `AGENTS.md` and have test coverage in `internal/log`. The proposed S3 warnings are recorded as alternatives because the client already strips a trailing slash and reports an empty region as a startup error.
