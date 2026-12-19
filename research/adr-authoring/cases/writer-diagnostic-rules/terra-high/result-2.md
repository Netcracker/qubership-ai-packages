### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

## Context

The backup job dumps PostgreSQL and uploads the dump to an S3-compatible bucket. Invalid configuration can prevent a
backup or expose credentials. Retaining backups for longer also increases storage costs.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`. The meeting
participants did not know whether a program reads the successful configuration check message.

The meeting notes report that the S3 client strips a trailing endpoint slash and rejects an empty region with
`region must not be empty`. Neither configuration has been observed in use.

### Goals

- **G1**. Give operators enough information to correct invalid configuration.
- **G2**. Prevent unnoticed exposure of credentials.

## Decision

We will check the backup job's configuration before connecting, stop the start for invalid settings, and report
configuration conditions that need operator attention.

### Terms

- **Stops the start**: the job exits with code 2 before connecting to anything. Configuration-checking code meets
  this outcome by returning an error that causes the job to exit with code 2.
- **Outside the cluster**: a host that is not a member of `<cluster host boundary>`. O1 asks how to determine
  membership.

### Rules

#### Startup checks

- **R1** (`configuration`, `job`). Before connecting to anything, the job checks every configuration setting. If a
  setting is invalid, the job stops the start.
- **R2** (`configuration`, `job`). If `BACKUP_SCHEDULE` is not a valid cron expression, the job stops the start and
  reports an error that names `BACKUP_SCHEDULE`.
- **R3** (`configuration`, `job`). If `COMPRESSION` is anything other than `gzip`, `zstd`, or `none`, the job stops
  the start and reports an error that names `COMPRESSION` and lists those three values.
- **R4** (`configuration`, `job`). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the job stops
  the start and reports an error that names `BACKUP_RETENTION_DAYS` and the range 1 through 365.
- **R5** (`configuration`, `job`). If `S3_ENDPOINT` uses `http://` for a host outside the cluster, the job stops
  the start.
- **R6** (`configuration`, `job`). When all configuration settings pass their checks, the job logs
  `configuration ok` before connecting to anything.

#### Warning

- **R7** (`configuration`, `job`). When `BACKUP_RETENTION_DAYS` is above 90, the job logs a warning at start containing
  `backup retention above 90 days`.

### Justification

Checking before connecting lets the job report configuration errors before starting external work (R1). Naming the
setting and accepted values helps an operator correct an error (R2, R3, R4; G1).

An external HTTP endpoint would send credentials in clear text while the upload could still succeed. Stopping the
start prevents that exposure from going unnoticed (R5; G2).

The retention warning makes a potential storage cost visible. Its text preserves the Alertmanager match (R7).
The successful-check message provides a startup marker; O2 asks whether its exact text is an interface (R6).

### Alternatives considered

- **A1. Connect before checking configuration.** A connection could occur before the job reports an invalid setting
  (R1).
- **A2. Permit an external HTTP S3 endpoint.** An upload could succeed while exposing credentials in clear text
  (R5; G2).

## Consequences

Negative:

- An installation using an external HTTP S3 endpoint cannot start under R5. This prevents unnoticed transmission of
  credentials in clear text.

## Open points

- **O1.** @storage-lead: What test defines a host inside the cluster for R5? For example, should membership use a
  maintained set of hosts or another deployment-defined boundary?
- **O2.** @storage-lead, with @sre-oncall: Does a program match `configuration ok`, or is the message read only by
  people? This determines whether R6 needs to preserve the exact text.
````

### Message to the user

The ADR is proposed. Acceptance is blocked by the cluster boundary in O1 and the possible consumer of `configuration ok` in O2.

I left the exact wording, single quotes, escaping, and remedy line of the `COMPRESSION` error out of the rules because the notes say people, rather than programs, read them. R3 preserves the information an operator needs.

I also left out the proposed warnings for a trailing `S3_ENDPOINT` slash and an empty `S3_REGION`: both cases are reported as unused, and the client already handles them. The repository-wide `run_id` and UTC timestamp requirements remain in `AGENTS.md` and its `internal/log` test.

Would you like to add an ADR reading guide? It would commit changes to mapped code to `Implements` and `Defers` trailers in commit messages and pull request descriptions.
