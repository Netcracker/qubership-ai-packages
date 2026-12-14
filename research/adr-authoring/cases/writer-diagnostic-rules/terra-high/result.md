### File: docs/adr/0001-check-backup-configuration.md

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

The backup job dumps a PostgreSQL database and uploads the dump to an S3-compatible bucket. Configuration errors can
prevent a backup or cause unexpected storage costs.

An upload to an external S3 endpoint over plain HTTP can succeed while sending credentials across the network in clear
text. The Alertmanager rule `BackupRetentionLong` matches the retention warning text.

## Decision

We will check backup configuration before the job connects, stop the start for invalid settings, and warn about long
retention.

### Terms

- **Stops the start**: the job exits with code 2 before connecting. `internal/config` can produce this outcome by
  returning an error to the job.
- **Outside the cluster**: a host that meets <criterion for hosts outside the cluster>.

### Rules

#### Configuration checks

- **R1** (`internal/config`, job). The job checks every configuration setting before connecting to any service.
- **R2** (`internal/config`, job). If a configuration setting is invalid, the job stops the start.
- **R3** (`internal/config`, job). If `BACKUP_SCHEDULE` is not a valid cron expression, the job stops the start and
  reports an error that names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`, job). If `COMPRESSION` is not `gzip`, `zstd`, or `none`, the job stops the start and
  reports an error that names `COMPRESSION` and lists those three values.
- **R5** (`internal/config`, job). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the job
  stops the start and reports an error that names the setting and the range.
- **R6** (`internal/config`, job). If `S3_ENDPOINT` uses `http://` for a host outside the cluster, the job stops
  the start.

#### Startup logs

- **R7** (`internal/config`, job). If `BACKUP_RETENTION_DAYS` is above 90, the job logs a warning at start containing
  the exact text `backup retention above 90 days`.
- **R8** (`internal/config`, job). When every configuration setting passes its check, the job logs
  `configuration ok` before connecting.

### Justification

Checking configuration before connecting exposes errors before the job performs network operations (R1–R5).
Rejecting plain HTTP for external endpoints protects credentials from clear-text transmission, even when the upload
would otherwise succeed (R6). Long retention can increase storage costs, and Alertmanager depends on the warning text
(R7). The success log marks the point at which configuration checks have passed (R8).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The S3 client strips the slash, and no participant knew of an
  endpoint configured with one. A warning would add a check for a case that is already handled.
- **A2. Warn when `S3_REGION` is empty.** The S3 client stops the start for an empty region, and no participant knew
  of a region configured empty. A warning would duplicate that failure.

## Consequences

Positive:

- Operators can identify invalid settings before a connection is attempted.
- Alertmanager can continue to match the long-retention warning.

Negative:

- A configuration using plain HTTP for an external endpoint cannot start until the endpoint or its configuration
  changes (R6).
- Configuration checks and their diagnostics require maintenance as settings change.

## Open points

- **O1.** How should the job determine whether an `S3_ENDPOINT` host is outside the cluster: by an explicit set of
  hosts, by a network or naming rule, or by another criterion? @storage-lead decides. This affects R6.
- **O2.** Does any program match `configuration ok`, or is it read only by people? If a program matches it, R8
  retains the exact text; otherwise, should the rule require a success log without fixing its wording? @storage-lead
  decides. This affects R8.
````

### Message to the user

The ADR is proposed. The definition of a host outside the cluster and the use of the `configuration ok` text remain open and block acceptance.

I left the exact wording, quoting, escaping, and remedy line of the `COMPRESSION` error out of the rules because people read those lines and no program matches them. The rule retains the setting name and accepted values. I also left out the two requested S3 warnings because the client already handles those cases and the notes report no known occurrences.

Would you like a reading guide for the ADRs? Adding one would commit changes to the mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
