### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job's configuration before it connects to anything

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. Operators
configure it through settings such as `BACKUP_SCHEDULE` and `S3_ENDPOINT`.

An upload over plain `http://` sends the S3 credentials in clear text and still succeeds, so nobody would notice the
exposure.

Longer retention raises storage costs. The SRE alert rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days`.

## Decision

We will have the backup job check its settings before it connects to anything, stop the start on a bad setting, and
report long retention and a successful check in its log.

### Terms

- **setting**: a configuration variable that the backup job reads, such as `COMPRESSION`.
- **stops the start**: the process exits with code 2 before it opens a connection to PostgreSQL, the S3 endpoint, or
  any other service. `internal/config` meets this by returning an error to the program's entry point.
- **cron expression**: a crontab expression with five fields: minute, hour, day of month, month, and day of week.
- **in-cluster host**: `<test that identifies a host inside the cluster>`.

### Rules

#### Order and outcome

- **R1** (`internal/config`, entry point). The job checks every setting before it opens any connection, and a setting
  that fails its check stops the start.

#### Settings

- **R2** (`internal/config`). A `BACKUP_SCHEDULE` value that is not a cron expression stops the start with an error
  that names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start with an error
  that names `COMPRESSION` and lists those three values.
- **R4** (`internal/config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start
  with an error that names `BACKUP_RETENTION_DAYS` and the range.
- **R5** (`internal/config`). An `S3_ENDPOINT` that uses `http://` with a host other than an in-cluster host stops the
  start.

#### Log records

- **R6** (`internal/config`). When `BACKUP_RETENTION_DAYS` is from 91 to 365, the job logs a warning at start with the
  message `backup retention above 90 days`.
- **R7** (`internal/config`, entry point). When every setting passes its check, the job logs `configuration ok` before
  it opens any connection.

### Justification

Naming the variable in a schedule error tells the operator what to fix (R2). Refusing an unencrypted endpoint outside
the cluster protects the credentials from an exposure that a successful upload would hide (R5).

## Consequences

Negative:

- An installation that uploads over `http://` to a host outside the cluster gets no backups until its `S3_ENDPOINT`
  is changed (R5).
- The warning text contains the threshold, so changing either the text or the threshold also requires a change to
  `BackupRetentionLong` (R6).

## Open points

- **O1.** How does the job tell that a host is inside the cluster? Candidates are a DNS suffix, such as `.svc` or
  `.svc.cluster.local`, or a list of allowed hosts kept in the repository. @storage-lead decides. Affects R5.
- **O2.** Does any program read `configuration ok`? If one does, the exact text stays in R7. If none does, the wording
  belongs in the code, and @storage-lead decides whether the job still has to log a success record. Affects R7.
- **O3.** Which cron format does `BACKUP_SCHEDULE` accept? The candidates are five fields only (assumed here), five
  fields and descriptors such as `@daily`, or a format with a seconds field. @storage-lead decides. Affects R2.
- **O4.** Does an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stop the start (assumed here), or
  does the job apply a default? @storage-lead decides. Affects R2, R3, and R4.
````

### Message to the user

I wrote the ADR as `Proposed`. It can't be `Accepted` until ADR-0001 O1, ADR-0001 O2, ADR-0001 O3, and ADR-0001 O4 are answered and the team signs off. ADR-0001 O3 and ADR-0001 O4 are gaps I found while writing; the notes don't raise them.

**Left out of the record**

- **Exact error wording for `COMPRESSION`** (the quoting, the `\t` and `\n` escaping, and the remedy line): people read these lines and no program does, so the wording belongs in the code. ADR-0001 R3 keeps what the reader needs, which is the setting and the accepted values.
- **Run id and UTC timestamps:** `AGENTS.md` already requires both through `internal/log`, and a test checks them.
- **Warning for a trailing slash in `S3_ENDPOINT`:** the S3 client strips the slash, and nobody has ever set one.
- **Warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`, and nobody has set it empty.

The notes don't say how the meeting settled the two warnings @sre-oncall asked for, so please tell @sre-oncall they are not in the record. I can add them if you still want them.

**To check**

- **Empty region:** does the S3 client's error occur before any connection, and does the job then exit with code 2? ADR-0001 R1 requires both if an empty region counts as a bad setting.
- **Endpoint error:** should the error under ADR-0001 R5 name `S3_ENDPOINT`? The notes don't say, so the rule doesn't require it.
- **Alert location:** Alertmanager routes alerts and doesn't read logs itself. The match on the warning text is probably defined elsewhere, such as in a Loki ruler, so confirm where `BackupRetentionLong` lives.
- **Meeting date:** you said the meeting was yesterday, but the notes are dated 2026-12-10 and today is 2026-12-24. The record doesn't include the meeting date.
