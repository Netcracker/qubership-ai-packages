### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

### Owner

@storage-lead

### Participants and approvers

- Job owner and decision maker, @storage-lead: approves this decision.
- SRE on call, @sre-oncall: participated in the meeting.

## Context

The backup job dumps PostgreSQL and uploads the dump to an S3-compatible bucket. Its configuration is read and checked in `internal/config`.

Long retention increases storage costs. The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`.

An upload over plain HTTP can succeed while credentials travel over the network in clear text. The meeting notes do not define how to distinguish a host outside the cluster from one inside it.

The S3 client strips a trailing slash from an endpoint and stops startup for an empty region. No one at the meeting knew of either configuration having been used.

## Decision

We will check the backup job's configuration before connecting and stop startup for invalid or unsafe settings. We will report actionable configuration errors and warn about long retention.

### Terms

- **Stops the start**: the backup job exits with code 2 before connecting. A configuration checker meets this outcome by returning an error that causes the job to exit with that code.
- **Host outside the cluster**: a host identified by `<test for a host outside the cluster>`; see O1.

### Rules

#### Startup and errors

- **R1** (`config`, `job`). The backup job checks every setting before it connects to anything. An invalid setting stops the start.
- **R2** (`config`, `job`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the error names `BACKUP_SCHEDULE`.
- **R3** (`config`, `job`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names `COMPRESSION` and all three accepted values.
- **R4** (`config`, `job`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 through 365 stops the start, and the error names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R5** (`config`, `job`). An `S3_ENDPOINT` using `http://` for a host outside the cluster stops the start.

#### Startup logs

- **R6** (`config`, `job`). When `BACKUP_RETENTION_DAYS` is above 90 and within the range accepted by R4, the backup job emits a startup warning containing the exact text `backup retention above 90 days`.
- **R7** (`config`, `job`). When every setting passes its configuration check, the backup job logs `configuration ok` before connecting.

### Justification

Checking before connecting makes configuration failures visible before the job interacts with other systems (R1). Naming the invalid setting and its accepted values or range helps an operator correct it (R2, R3, R4).

The retention warning makes the cost of long retention visible, and its text preserves the Alertmanager match (R6). Refusing plain HTTP to a host outside the cluster prevents a successful upload from exposing credentials without an obvious failure (R5).

### Alternatives considered

- **A1. Connect before checking all settings.** Rejected by R1: a configuration error could be discovered after the job has already connected.
- **A2. Allow plain HTTP to a host outside the cluster.** Rejected by R5: an upload can succeed while exposing credentials.

## Consequences

Negative:

- An installation using plain HTTP to a host outside the cluster cannot start until its endpoint or transport changes (R5).
- The Alertmanager match constrains changes to the retention warning text (R6).

## Open points

- **O1.** How should the job identify a host outside the cluster: by an explicit, maintained set of cluster hosts or networks, or by another test? @storage-lead decides. This affects R5.
- **O2.** Does a program match `configuration ok`, so that its exact text must remain an interface, or is it intended only for people? @storage-lead decides. This affects R7.
````

### Message to the user

The ADR is proposed. O1 and O2 need decisions before it can be accepted.

The requested warnings for a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION` are omitted: neither case is known to occur, the client already handles both, and neither would otherwise fail unnoticed. The repository-wide `run_id` and UTC timestamp requirements already live in `AGENTS.md` and are tested in `internal/log`.

Would you also like a reading guide for the ADRs? It would commit changes to mapped code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
