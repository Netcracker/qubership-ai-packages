### File: docs/adr/0001-check-configuration-before-connecting.md

````markdown
# Check the backup job's settings before it connects, and stop the start on a bad setting

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: approves R1 to R7.
- On-call SRE, `sre-oncall`: participant, runs the alerts that read the job's logs.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. It reads its configuration from environment variables, and `internal/config` reads and checks them. The team
settled how the job checks its configuration at a meeting on 2026-12-10.

A bad setting that the job finds only after it connects shows up late, in the middle of a run. A `BACKUP_SCHEDULE`,
`COMPRESSION`, or `BACKUP_RETENTION_DAYS` with a value the job cannot use leaves the operator guessing which variable to
fix unless the error names it.

Storage costs climb with the number of days the job keeps each dump. The Alertmanager rule `BackupRetentionLong` matches
the exact log text `backup retention above 90 days`.

With an `S3_ENDPOINT` whose scheme is `http`, the S3 client sends its requests, including their authorization headers and
the dump, over the network unencrypted. The upload still succeeds, so nothing in the run shows the problem.

## Decision

We will check the job's settings before it opens any connection, and stop the start with exit code 2 when a setting
fails its check.

### Terms

- **stops the start**: the job exits before it opens a connection to PostgreSQL or to the bucket. `internal/config`
  meets a rule that requires this by returning an error.
- **valid cron expression**: a cron expression of five fields: minute, hour, day of month, month, and day of week.
- **in-cluster host**: a host whose name ends with `<cluster DNS suffix>`.

### Rules

#### Exit code

- **R1** (`main`). When a rule of this record stops the start, the job exits with exit code 2.

#### Values of the settings

- **R2** (`internal/config`). A `BACKUP_SCHEDULE` that is unset or is not a valid cron expression stops the start, and
  the error names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`). A `COMPRESSION` that is unset or has a value other than `gzip`, `zstd`, or `none` stops the
  start, and the error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`internal/config`). A `BACKUP_RETENTION_DAYS` that is unset or is not a decimal integer from 1 to 365 stops the
  start, and the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`internal/config`). When `BACKUP_RETENTION_DAYS` is from 91 to 365, the job logs a warning at start with the
  message `backup retention above 90 days`, and the start continues.

#### Transport to the bucket

- **R6** (`internal/config`). An `S3_ENDPOINT` whose scheme is `http` and whose host is not an in-cluster host stops the
  start, and the error names `S3_ENDPOINT`. This applies to an existing installation on upgrade too.

#### Start

- **R7** (`internal/config`). When no rule of this record stops the start, the job logs `configuration ok` before it
  opens a connection to PostgreSQL or to the bucket.

### Implementation notes

Adds no requirement. Let `internal/config` return one error type for a setting that fails its check, and let `main` map
that type to exit code 2, so that a new check needs no change in `main`. A table-driven test in `internal/config` with one
row per setting and value covers R2 to R6. Reporting every failing setting in one run, rather than only the first,
saves an operator a restart for each bad variable.

### Justification

An operator can fix a bad setting only if the error names it, and, for a setting with a fixed set or range of values,
shows the values it accepts (R2, R3, R4). Exit code 2 lets the scheduler and the operator tell a configuration failure
from a failure during the dump or the upload (R1). Checking before the job connects keeps a bad setting from causing a
half-finished run (R2 to R7).

The warning above 90 days makes the storage cost of a long retention visible, and the `BackupRetentionLong` alert depends
on its exact text, so the text is part of the job's interface (R5).

A plain `http` endpoint outside the cluster exposes the requests and the dump on the network, and the run succeeds
anyway, so only a stopped start makes the problem visible (R6).

### Alternatives considered

- **A1. Log a warning for a plain `http` endpoint outside the cluster and upload anyway.** Rejected by R6: the run would
  succeed, and nobody reads a warning from a job that succeeds.
- **A2. Fall back to `none` for an unknown `COMPRESSION` value.** Rejected by R3: an operator who wrote `zstd` with a
  typo would get uncompressed dumps without noticing.
- **A3. Clamp `BACKUP_RETENTION_DAYS` into the range from 1 to 365.** Rejected by R4: the job would keep dumps for a
  period nobody configured.
- **A4. Let a bad setting fail when the code first uses it, such as in the S3 client during the upload.** Rejected by
  R2, R3, R4, and R6: the run would fail after the dump, not at start.

## Consequences

Positive:

- A failed start leaves no partial dump and no partial upload in the bucket.

Negative:

- An installation that uploads to a plain `http` endpoint outside the cluster stops starting after the upgrade, until
  its operator moves the endpoint to `https` (R6).
- The text `backup retention above 90 days` cannot change without a change to the `BackupRetentionLong` rule (R5).

## Open points

- **O1.** Which hosts count as in-cluster hosts? Answers under consideration: names that end with the cluster's DNS
  suffix, such as `.svc.cluster.local`, or a named set of hosts kept in one file in the repository. The second answer
  would also cover IP addresses in the cluster's networks and `localhost`. `storage-lead` decides. Affects R6.
- **O2.** R2, R3, and R4 assume that an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stops the
  start. The other answer is a default value for each one, which this record would then state. `storage-lead` decides.
  Affects R2, R3, and R4.
- **O3.** The definition of a valid cron expression assumes five fields. Answers under consideration: five fields only,
  six fields with seconds, or either form, with or without descriptors such as `@daily`. `storage-lead` decides. Affects
  R2.
- **O4.** Does any program, such as a log-based alert or a dashboard, match the text `configuration ok`? If one does,
  R7 keeps the exact text. If none does, R7 keeps only the log record before the connections, and the text goes back to
  the code. `storage-lead` decides, after `sre-oncall` checks the alert rules and dashboards. Affects R7.
````

### Message to the user

I wrote the first decision record in the repository as `docs/adr/0001-check-configuration-before-connecting.md` with the status `Proposed`. It has seven numbered rules and four open points. It can't become `Accepted` until O1 to O4 are answered and `storage-lead` signs off.

**Left out of the rules on purpose:**

- **Wording of the `COMPRESSION` error.** The notes describe the exact format: `invalid value for COMPRESSION: '<value>'`, the single quotes, `\t` and `\n` escaped, and the remedy line. Only people read these lines, so the rule (R3) only requires that the error names the setting and lists the three values. The wording stays in the code and can change freely. If you still want the exact format fixed in the record, tell me and I'll add it as a rule.
- **Warnings for an `S3_ENDPOINT` with a trailing slash and an empty `S3_REGION`.** `sre-oncall` asked for both. Nobody has ever set either value, and the S3 client already handles each case: it strips the slash, and it stops the start with `region must not be empty`. Each warning would need code, a test, and a review of every change, and it would catch nothing that goes unnoticed today. If `storage-lead` wants them anyway, knowing that cost, I'll add them.
- **Run id and UTC timestamps in every log record.** This applies to every component. `AGENTS.md` and the test in `internal/log` already cover it, so this record doesn't repeat it.

**Choices I made that you should check:**

- The notes don't say what the `S3_ENDPOINT` error must contain. I had R6 require that it names `S3_ENDPOINT`, the same as R2 to R4.
- "Outside the cluster" isn't something a reviewer can check, so R6 uses the term "in-cluster host" with a placeholder suffix. O1 asks how to define it.
- The notes say nothing about unset variables. O2 records my assumption that an unset variable stops the start.
- The notes don't say which cron syntax counts as valid. O3 records my assumption of five fields.
- Nobody knew whether anything reads `configuration ok`, so R7 keeps the exact text for now, and O4 asks.

**Questions:**

1. Does `sre-oncall` approve anything, for example R5 because their alert depends on its text, or are they only a participant?
2. Do you want a reading guide in `docs/adr/README.md`, plus a paragraph in `AGENTS.md` pointing to it? The guide maps each part of the code to the records that govern it. It also commits the team to ending every commit message and pull request description for that code with `Implements:` and `Defers:` lines that name the rules the change delivers or postpones. Without a guide, the record still applies, but no change has to carry those lines.
