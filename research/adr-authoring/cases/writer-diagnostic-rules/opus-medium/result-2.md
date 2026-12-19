### File: docs/adr/0001-backup-job-configuration-check.md

````markdown
# Check the settings of the backup job before it connects, and stop the start on a bad value

## Status

Proposed

## Context

The pg-backup job is written in Go. Every night it dumps a PostgreSQL database and uploads the dump to an
S3-compatible bucket. It reads its settings from environment variables, and `internal/config` reads and checks them.

The owner of the job, @storage-lead, met with @sre-oncall on 2026-12-10 to settle how the job checks its configuration.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days` in the job's log.

The S3 credentials go to whatever host `S3_ENDPOINT` names. With an `http://` endpoint they cross the network in clear
text, and the upload still succeeds.

## Decision

We will check every setting of the backup job before it opens any connection. A setting with a bad value stops the
start with exit code 2, and the error names the setting.

### Terms

- **value**: the text of an environment variable as the process receives it. An unset variable has the empty value.
- **connection**: a network connection to the PostgreSQL database or to the S3-compatible bucket.
- **stops the start**: the process exits before it opens any connection. `internal/config` meets a rule that uses this
  term by returning an error that the entry point turns into the exit.
- **cluster-internal host**: a host that `<test for a cluster-internal host>`.

### Rules

#### Stopping the start

- **R1** (`main`). When a rule of this record stops the start, the process exits with code 2.

#### Values of the settings

- **R2** (`internal/config`). A value of `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and
  the error names `BACKUP_SCHEDULE`. A valid cron expression is one that the parser the job uses to schedule its runs
  accepts.
- **R3** (`internal/config`). A value of `COMPRESSION` other than exactly `gzip`, `zstd`, or `none` stops the start,
  and the error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`internal/config`). A value of `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 inclusive
  stops the start, and the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`internal/config`). A value of `BACKUP_RETENTION_DAYS` from 91 to 365 inclusive makes the job log, at start,
  a warning record whose message is `backup retention above 90 days`. The start goes on.
- **R6** (`internal/config`). A value of `S3_ENDPOINT` whose scheme is `http`, in any letter case, and whose host is
  not a cluster-internal host stops the start, and the error names `S3_ENDPOINT`.

#### A passed check

- **R7** (`internal/config`). When no rule of this record stops the start, the job logs `configuration ok` before it
  opens any connection.

### Implementation notes

Adds no requirement. Keep every check in `internal/config`, and have it return one error that the entry point maps to
exit code 2. Test the checks with a table of values per setting that includes the boundaries: 0, 1, 90, 91, 365, and
366 for `BACKUP_RETENTION_DAYS`, `GZIP` and the empty value for `COMPRESSION`, and `HTTP://` for `S3_ENDPOINT`. The
wording of each error, how it quotes and escapes the value, and any line that tells the operator what to set are the
code's choice.

### Justification

An operator who reads the error has to know which variable to fix, so each error names its setting (R2, R3, R4, R6).
Where the setting takes a fixed set or a range, the error also gives the accepted values, so that the operator can fix
it without opening the code (R3, R4).

Storage costs climb with retention, so a long retention gets a warning rather than a stop (R5). The warning text is
fixed because the Alertmanager rule `BackupRetentionLong` matches it, which makes the text a published interface (R5).

A plain `http://` endpoint outside the cluster sends the credentials in clear text, and the upload still succeeds, so
the mistake would go unnoticed. Stopping the start makes it visible (R6).

The meeting notes record no reason for exit code 2 (R1).

### Alternatives considered

- **A1. Log a warning for an `http://` endpoint outside the cluster and go on with the upload.** Rejected by R6: the
  upload succeeds, so nobody acts on the warning, and the credentials keep crossing the network in clear text.

## Consequences

Negative:

- An installation that already runs with an `http://` endpoint to a host that is not a cluster-internal host stops at
  its next start after the upgrade (R6). The same holds for a value that R2, R3, or R4 rejects. In return, no run uses
  a configuration that the team has ruled out.
- A change to the warning text of R5 breaks the Alertmanager rule `BackupRetentionLong`, so the two change together.

## Open points

- **O1.** Which hosts count as cluster-internal hosts for R6? The answers under consideration are a host name that ends
  in `.svc` or `.svc.cluster.local`, or a named set of hosts kept in one file in the repository. @storage-lead decides.
  Affects R6.
- **O2.** R2 assumes that a valid cron expression is one that the parser the job uses to schedule its runs accepts,
  so that the check and the scheduler agree. The alternative is a fixed dialect, such as the five-field form.
  @storage-lead decides. Affects R2.
- **O3.** R2, R3, and R4 assume that an unset variable stops the start, because it has the empty value. The
  alternative is a default value for an unset variable, which the record would then name. @storage-lead decides.
  Affects R2, R3, and R4.
- **O4.** R6 assumes that the error names `S3_ENDPOINT`, as the errors of R2, R3, and R4 name their settings. The
  meeting notes do not say what the error contains. @storage-lead decides. Affects R6.
- **O5.** Does any program, such as an alert rule or a dashboard, match the text `configuration ok`? If one does, R7
  keeps the text. If none does, the line is only for people, and R7 either requires a record that says the check
  passed without fixing its text, or goes away. @storage-lead decides, after @sre-oncall checks the alert rules and
  dashboards. Affects R7.
````

### Message to the user

I wrote the record as `docs/adr/0001-backup-job-configuration-check.md`. The repository has no records yet, so the
directory, the file name pattern, and the template are the defaults. I left out Owner and Participants because nothing
in the repository asks for them. The status is `Proposed` because O1 to O5 are open, and each one blocks acceptance:

- **O1**: which hosts count as "inside the cluster" for the `http://` rule. The rule can't be checked until that set is
  defined.
- **O2**: which cron dialect counts as valid for `BACKUP_SCHEDULE`.
- **O3**: whether an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stops the start or gets a
  default.
- **O4**: whether the `S3_ENDPOINT` error names the variable. The notes don't say.
- **O5**: whether anything reads `configuration ok`. Nobody at the meeting knew, so R7 keeps the exact text for now.

Some points from the notes are not in the record:

- **The error format for `COMPRESSION`**: the single quotes, the `\t` and `\n` escaping, and the remedy line "set
  COMPRESSION to one of gzip, zstd, none". Only people read these lines, so the wording belongs in the code. The
  record only requires the error to name the setting and list the three values (R3). If you want the exact format
  fixed in the record anyway, tell me and I'll add it as a rule.
- **The warnings @sre-oncall asked for**: one when `S3_ENDPOINT` ends with a slash, and one when `S3_REGION` is empty.
  Each would cost code, a test, and a review of every change, for a case nobody has hit that already can't go
  unnoticed. The S3 client strips the slash, and it already stops the start with `region must not be empty`. If
  @storage-lead wants them anyway now that the cost is clear, I'll add them as rules.
- **Run id and UTC timestamps**: these apply to every component, not just this job. Their home is `AGENTS.md` and the
  test in `internal/log`, so the record doesn't repeat them.

The record has no Confirmation section because no tests for these rules exist yet. Add entries as the tests land.
I tagged R1 `main` for the program's entry point because I couldn't see its path. Change the tag to the real package
if it has another name.

I didn't add a reading guide in `docs/adr/README.md`. Adding one commits the team to ending every commit message and
pull request description that touches the mapped code with `Implements:` and `Defers:` trailers. Do you want a guide?
