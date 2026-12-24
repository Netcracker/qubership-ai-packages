### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check backup configuration before connecting

## Status

Proposed

## Context

The backup job dumps PostgreSQL and uploads the dump to an S3-compatible bucket. The meeting on 2026-12-10 identified
configuration errors that operators need to correct before a run can proceed.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`. The meeting did
not establish whether a program reads the `configuration ok` log line.

An upload to an external S3 endpoint over plain HTTP can succeed while exposing credentials on the network.

### Goals

- **G1**. Give operators enough information to correct invalid settings.
- **G2**. Prevent unnoticed exposure of credentials.
- **G3**. Make long retention periods visible because storage costs rise with retention.

## Decision

We will check the backup job's configuration before connecting and stop the start for invalid settings. We will warn
operators about long retention periods and preserve log text used by automated consumers.

### Terms

- **Stops the start**: the job exits with code 2 before making a connection. Configuration code meets this outcome by
  returning an error that causes the job to exit.
- **External host**: a host outside the cluster, as determined by `<cluster host boundary>`.

### Rules

#### Validation

- **R1** (`internal/config`, `backup job`). The job checks every setting before making a connection and stops the start
  if any setting is invalid.
- **R2** (`internal/config`). If `BACKUP_SCHEDULE` is not a valid cron expression, the job stops the start and reports
  an error naming `BACKUP_SCHEDULE`.
- **R3** (`internal/config`). If `COMPRESSION` is not `gzip`, `zstd`, or `none`, the job stops the start and reports
  an error naming `COMPRESSION` and listing those three values.
- **R4** (`internal/config`). If `BACKUP_RETENTION_DAYS` is not a whole number from 1 through 365, the job stops the
  start and reports an error naming `BACKUP_RETENTION_DAYS` and the range 1 through 365.
- **R5** (`internal/config`). If `S3_ENDPOINT` uses `http://` and its host is an external host, the job stops the
  start.

#### Startup logs

- **R6** (`backup job`). At start, if `BACKUP_RETENTION_DAYS` is valid and above 90, the job logs a warning containing
  the exact text `backup retention above 90 days`.
- **R7** (`backup job`). After every setting passes validation and before making a connection, the job logs
  `configuration ok`.

### Justification

R2, R3, and R4 identify the settings operators need to fix (G1). R5 prevents the credential exposure described in
Context (G2). R6 makes long retention visible and preserves the text used by `BackupRetentionLong` (G3).

### Alternatives considered

- **A1. Warn when `S3_ENDPOINT` ends with a slash.** The meeting notes report that the S3 client strips the slash and
  that nobody has set one.
- **A2. Warn when `S3_REGION` is empty.** The meeting notes report that the S3 client stops the start with an error
  when the region is empty and that nobody has set it empty.

## Consequences

Negative:

- R5 prevents an upload over plain HTTP to an external host, including one that would otherwise succeed. This avoids
  sending credentials in clear text.

## Open points

- **O1.** What test identifies a host as outside the cluster for R5? Should the boundary use a maintained set of
  cluster hosts or another verifiable criterion? @storage-lead decides.
- **O2.** Which cron syntax and parser define a valid `BACKUP_SCHEDULE` for R2? @storage-lead decides.
- **O3.** Does any program match `configuration ok`? If so, which consumer and matching contract require the exact
  text in R7? If not, should R7 require a success log without fixing its wording? @storage-lead decides with
  @sre-oncall.
````

### Message to the user

The ADR is proposed because the cluster boundary, cron syntax, and possible consumer of `configuration ok` need decisions.

I left the exact `COMPRESSION` error wording, quoting, escaping, and remedy line out of the rules because the notes say people read them; the rule preserves the setting name and accepted values. I also left out the two requested S3 warnings: the reported cases are rare, and the client either handles the slash or reports the empty region. The repository-wide `run_id` and UTC timestamp requirements already have a home in `AGENTS.md` and a test.

Would you like an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions. The [ADR authoring skill](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-dvk_zqes/skills/adr-authoring/SKILL.md) says, “Before you add a guide, ask the user, and name that commitment in the question.”
