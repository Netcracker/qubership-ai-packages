### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

### Owner

@storage-lead

### Participants and approvers

- Job owner, @storage-lead: decides and approves the configuration checks.
- SRE on call, @sre-oncall: participant.

## Context

The backup job dumps PostgreSQL and uploads the dump to an S3-compatible bucket. Configuration is read and checked in
`internal/config`.

Long retention increases storage costs. The Alertmanager rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days`.

An upload over plain HTTP to a host outside the cluster can succeed while credentials travel over the network in clear
text.

## Decision

We will check the backup job's configuration before connecting and stop the start when a setting is invalid. We will
report configuration problems to operators and warn about long retention.

### Terms

- **Stops the start**: the job exits with code 2 before connecting to any service. A configuration library meets this
  outcome by returning an error that causes the job to exit.
- **Host outside the cluster**: a host that meets <the cluster boundary test chosen in O1>.

### Rules

#### Startup checks

- **R1** (`backup job`, `configuration`). The backup job checks every setting before connecting to any service. If a
  setting is invalid, the job stops the start.
- **R2** (`configuration`, `backup job`). If `BACKUP_SCHEDULE` is not a valid cron expression, the backup job stops
  the start and reports an error that names `BACKUP_SCHEDULE`.
- **R3** (`configuration`, `backup job`). If `COMPRESSION` is not `gzip`, `zstd`, or `none`, the backup job stops
  the start and reports an error that names `COMPRESSION` and lists those three values.
- **R4** (`configuration`, `backup job`). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the
  backup job stops the start and reports an error that names `BACKUP_RETENTION_DAYS` and the range.
- **R5** (`configuration`, `backup job`). If `S3_ENDPOINT` uses `http://` for a host outside the cluster, the backup
  job stops the start.

#### Startup logs

- **R6** (`backup job`). If `BACKUP_RETENTION_DAYS` is above 90 and within its valid range, the backup job logs a
  startup warning containing the exact text `backup retention above 90 days`.
- **R7** (`backup job`). When every setting passes its check, the backup job logs `configuration ok` before connecting
  to any service.

### Justification

Checking before connecting gives operators a configuration error before the job begins external work (R1). Naming the
setting and its accepted values or range helps operators correct invalid input (R2, R3, R4).

Long retention can increase storage costs, and the existing Alertmanager rule depends on the warning text (R6).
Rejecting external plain HTTP prevents credentials from traveling in clear text in a case where the upload could
otherwise succeed (R5).

### Alternatives considered

- **A1. Connect before checking all settings.** Rejected by R1: the job could begin external work before reporting a
  configuration error.
- **A2. Allow plain HTTP to an S3 host outside the cluster.** Rejected by R5: an upload could succeed while exposing
  credentials in transit.

## Consequences

Negative:

- An installation using plain HTTP for an S3 host outside the cluster cannot start until its endpoint changes (R5).
- The retention warning text is coupled to the Alertmanager rule (R6).

## Open points

- **O1.** How should the job determine whether an S3 host is outside the cluster: by a maintained set of hostnames,
  a network boundary, or another test? @storage-lead decides. This affects R5.
- **O2.** Which cron syntax defines a valid `BACKUP_SCHEDULE` expression? @storage-lead decides. This affects R2.
- **O3.** Does any program consume the exact `configuration ok` text, or is it only for people? @storage-lead decides
  whether R7 must preserve the exact text.
````

### Message to the user

The ADR is proposed. The cluster boundary, cron syntax, and consumer of `configuration ok` remain open points and block acceptance.

I left out warnings for a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION`: neither has occurred, the client handles both, and neither case would silently expose credentials or go unnoticed.

Would you like a reading guide for the ADRs? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
