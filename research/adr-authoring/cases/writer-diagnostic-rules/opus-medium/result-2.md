### File: docs/adr/0001-check-configuration-before-connecting.md
````markdown
# Check every setting of the backup job before it connects, and stop the start on a bad setting

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: decides, and approves R1 to R7.
- On-call SRE, `sre-oncall`: consulted. Owns the Alertmanager rule `BackupRetentionLong`, which depends on R5.

## Context

`example/pg-backup` is a Go job. Every night it dumps a PostgreSQL database and uploads the dump to an S3-compatible
bucket. The job reads its configuration from environment variables, and `internal/config` reads and checks it.

When a setting is wrong, an operator has to learn two things: that the job did not run, and which variable to fix. If
the job connects to PostgreSQL or to the bucket before it finds a bad setting, it can fail halfway through a run, and the
error then points at a connection rather than at the setting.

Storage costs grow with retention. The Alertmanager rule `BackupRetentionLong` matches the exact text of the job's
warning about long retention.

`S3_ENDPOINT` can name a plain `http://` URL. With such a URL, the upload succeeds, and the bucket credentials cross the
network in clear text. Nothing in the job's output shows this.

## Decision

We will check every setting this record constrains before the job opens any network connection. A bad setting stops
the start with exit code 2 and an error that names the setting.

### Terms

- **stops the start**: the outcome R1 states. `internal/config` meets it by returning an error, and the `main` package
  turns that error into the outcome.
- **valid cron expression**: a value that the cron parser the job schedules with accepts.
- **plain HTTP endpoint**: a value of `S3_ENDPOINT` whose URL scheme is `http`, compared case-insensitively.
- **cluster host**: a host that `<cluster host test>` matches (O1).

### Rules

#### When the job checks

- **R1** (`config`, `main`). The job runs the checks of R2, R3, R4, and R6 before it opens any network connection.
  Where one of those checks fails, the process exits with exit code 2 and opens no network connection.
- **R7** (`main`). When every check of R2, R3, R4, and R6 passes, the job logs a record whose message is
  `configuration ok` before it opens any network connection (O3).

#### Schedule, compression, and retention

- **R2** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the job logs an error
  that names `BACKUP_SCHEDULE` (O2).
- **R3** (`config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start, and the job logs an error that
  names `COMPRESSION` and lists `gzip`, `zstd`, and `none` (O2).
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` that is not a decimal integer from 1 to 365 stops the start, and the job
  logs an error that names `BACKUP_RETENTION_DAYS` and the range 1 to 365 (O2).
- **R5** (`config`). When `BACKUP_RETENTION_DAYS` is from 91 to 365, the job logs one record per run at warning level
  before the dump starts, and the message of that record is exactly `backup retention above 90 days`.

#### Endpoint

- **R6** (`config`). A plain HTTP endpoint whose host is not a cluster host stops the start, and the job logs an error
  that names `S3_ENDPOINT` (O1, O4).

### Implementation notes

Adds no requirement. Let `internal/config` return one error value that carries every failed check, so that an operator
fixes all bad settings in one pass. Let the `main` package map any error from `internal/config` to exit code 2 and map
no other error to that code, so that exit code 2 means a configuration error and nothing else.

### Justification

A check that runs before any connection fails before the run has done anything, and the failure points at the setting
instead of at a connection (R1). A dedicated exit code lets a scheduler or an operator tell a configuration error from a
failed dump without reading the log (R1).

Each error names the variable, and lists the accepted values or the range where these are fixed, so that the operator
can fix the setting without reading the code (R2, R3, R4, R6).

Retention above 90 days is allowed, but storage costs grow with it, so the job warns instead of stopping (R5). The
Alertmanager rule `BackupRetentionLong` matches the text of that warning, which makes the text an interface, and a
change to the wording would silence the alert without any error (R5).

A plain HTTP endpoint outside the cluster sends the credentials in clear text, and the upload still succeeds, so a
warning would go unnoticed. Stopping the start is the only outcome that someone notices (R6).

### Alternatives considered

- **A1. Check each setting only when the job first uses it, for example `COMPRESSION` when the upload starts.**
  Rejected by R1: the job would fail after it had connected and dumped, and the error would arrive hours after the
  start.
- **A2. Fall back to a default when `COMPRESSION` holds an unknown value.** Rejected by R3: the job would write dumps
  with a compression the operator did not choose, and nothing would show it.
- **A3. Log a warning and continue when `S3_ENDPOINT` is a plain HTTP endpoint outside the cluster.** Rejected by R6:
  the upload succeeds, so nobody reads the warning while the credentials cross the network in clear text.

## Consequences

Positive:

- A scheduler can treat exit code 2 as "fix the configuration" and avoid retrying a run that cannot succeed (R1).

Negative:

- An installation that uploads through a plain HTTP endpoint to a host other than a cluster host stops starting after
  the upgrade, until the operator switches `S3_ENDPOINT` to `https://` (R6).
- An installation with `BACKUP_RETENTION_DAYS` above 365 stops starting after the upgrade (R4).
- The text `backup retention above 90 days` cannot change without a new record and a matching change to the
  Alertmanager rule `BackupRetentionLong` (R5).

## Open points

- **O1.** Which hosts count as cluster hosts in R6? Answers under consideration: a host name that ends with the
  cluster's service domain, such as `.svc.cluster.local`; a named set of hosts kept in one file in the repository; a
  private IP range. An IP address given as the host needs an answer too. `storage-lead` decides, with `sre-oncall`.
  Affects R6.
- **O2.** R2, R3, and R4 assume that an unset or empty variable counts as an invalid value and stops the start, and that
  none of the three settings has a default. `storage-lead` decides whether any of them gets a default instead. Affects
  R2, R3, and R4.
- **O3.** Does any program read the line `configuration ok`, such as a log query, a dashboard, or an alert? If one does,
  R7 stays as written. If none does, the line is text that only people read, and R7 is removed. `storage-lead` decides,
  after `sre-oncall` checks the alert rules and dashboards. Affects R7.
- **O4.** The meeting did not say what the error for R6 contains. R6 assumes that it names `S3_ENDPOINT`, as the errors
  of R2, R3, and R4 name their settings. `storage-lead` confirms this or changes it. Affects R6.
````

### Message to the user

I wrote the record as `docs/adr/0001-check-configuration-before-connecting.md`. The repository has no `docs/adr/` yet, so this is ADR-0001. Its status is `Proposed`, and open points O1 to O4 block acceptance:

- **O1:** which hosts count as "inside the cluster" for the `http://` check. The rule uses the placeholder `<cluster host test>` until someone decides.
- **O2:** I assumed that an unset or empty `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stops the start and that none of them has a default. Is that right?
- **O3:** nobody knew whether anything reads `configuration ok`. R7 keeps the line until someone finds out. If nothing reads it, R7 can go.
- **O4:** I assumed the `http://` error names `S3_ENDPOINT`.

I left these items from the notes out of the rules:

- **How the `COMPRESSION` error is worded:** the single quotes, the `\t` and `\n` escaping, and the remedy line "set COMPRESSION to one of gzip, zstd, none". Only people read this text, so its wording belongs in the code. The record still requires the error to name `COMPRESSION` and list the three values. If you want the exact wording fixed in the record anyway, tell me and I'll add a rule. Every later change to the text would then need a new ADR.
- **Run id and UTC timestamps on every log record:** `AGENTS.md` and the test in `internal/log` already cover these for every component, so a record about one feature shouldn't repeat them.
- **@sre-oncall's warning for a trailing slash on `S3_ENDPOINT`:** the S3 client strips the slash anyway, and nobody has ever set one, so the warning would cost code and a test while protecting against nothing.
- **@sre-oncall's warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`, and nobody has ever left it empty. If @storage-lead wants either warning anyway, now that the cost is clear, I'll add it as a rule.

By contrast, R5 keeps the exact text `backup retention above 90 days`, because the Alertmanager rule `BackupRetentionLong` matches it.

Other questions:

1. The notes list @sre-oncall as present but don't say what they approve. I listed them as consulted. Should they approve R5, since their alert depends on it?
2. The layer tags `config` and `main` are my guesses for `internal/config` and the job's entry point, because the repository has no reading guide. Do you want a guide in `docs/adr/README.md` that maps layers to paths? It would mean every change to the mapped code ends its commit message and pull request description with `Implements:` and `Defers:` trailers that name ADR rules. I haven't added one.
