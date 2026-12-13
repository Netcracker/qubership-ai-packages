### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job's settings before it connects, and stop the start on a bad setting

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: decides and approves R1 to R6.
- On-call SRE, `sre-oncall`: participant. Owns the Alertmanager rule `BackupRetentionLong`, which depends on R4.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. It reads its settings from environment variables, and the package `internal/config` reads and checks them.

Raising `BACKUP_RETENTION_DAYS` makes storage costs climb. The Alertmanager rule `BackupRetentionLong` alerts on the
retention warning by matching its exact text.

When `S3_ENDPOINT` uses plain `http://`, the job sends the S3 credentials over the network in clear text. The upload
still succeeds, so the job's result does not show the problem.

## Decision

We will check the backup job's settings before the job opens any connection, and stop the start when a setting has a
value the job cannot use safely.

### Terms

- **stops the start**: the job process exits with exit code 2 before it opens a connection to PostgreSQL or to the S3
  endpoint. `internal/config` meets a rule that requires this by returning an error, and the entry point turns that
  error into exit code 2.
- **value**: the content of the environment variable that holds a setting. An unset variable has the empty string as
  its value (O2).
- **cluster host**: `<test that decides whether a host is inside the cluster>` (O3).

### Rules

#### Schedule

- **R1** (`internal/config`, `main`). When the value of `BACKUP_SCHEDULE` is not a valid cron expression in the
  standard five-field syntax, the job stops the start, and the error names `BACKUP_SCHEDULE`.

#### Compression

- **R2** (`internal/config`, `main`). When the value of `COMPRESSION` is not exactly `gzip`, `zstd`, or `none`, the job
  stops the start, and the error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.

#### Retention

- **R3** (`internal/config`, `main`). When the value of `BACKUP_RETENTION_DAYS` is not a whole number from 1 to 365
  written in decimal digits only, the job stops the start, and the error names `BACKUP_RETENTION_DAYS` and the range 1
  to 365.
- **R4** (`internal/config`). When the value of `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs
  a record at warning level whose message is exactly `backup retention above 90 days` before it opens a connection, and
  the start continues.

#### Endpoint

- **R5** (`internal/config`, `main`). When `S3_ENDPOINT` has the scheme `http`, matched case-insensitively, and its
  host is not a cluster host, the job stops the start, and the error names `S3_ENDPOINT`.

#### Configuration passes

- **R6** (`internal/config`). When no setting breaks R1, R2, R3, or R5, the job logs a record whose message is exactly
  `configuration ok` before it opens a connection.

### Implementation notes

Adds no requirement. Let `internal/config` check every setting in one pass and return one error that lists every
setting at fault, so that an operator can fix all of them before the next start. The entry point calls the check
before it builds the PostgreSQL or S3 client.

### Justification

An operator who reads the error has to know which environment variable to fix. Where a setting accepts a fixed set or
a range, the operator also has to know which values the job accepts (R1, R2, R3, R5).

Retention above 90 days makes storage costs climb, so the job warns about it without stopping the start. The warning
text stays fixed because `BackupRetentionLong` matches it exactly (R4).

Credentials sent in clear text to a host outside the cluster can be read by anyone on the network path. The upload
succeeds anyway, so a warning would go unread, and only a stopped start makes the problem visible (R5).

Nobody at the meeting knew whether a program reads `configuration ok`, so the text stays fixed until O4 is answered
(R6).

### Alternatives considered

- **A1. Check a setting when the code first uses it, such as `COMPRESSION` when the dump is compressed.** Rejected by
  R1, R2, R3, and R5: the job would have connected and started the dump before a bad value showed up.
- **A2. Log a warning for an `http://` endpoint outside the cluster and continue.** Rejected by R5: the upload
  succeeds, so nobody would act on the warning.

## Consequences

Positive:

- A misconfigured job fails within seconds of its start and leaves no partial dump or upload behind.

Negative:

- An installation that uploads over `http://` to a host that is not a cluster host stops the start after the upgrade,
  and needs an `https://` endpoint before its next run (R5).
- An installation whose `COMPRESSION` differs from `gzip`, `zstd`, or `none` only in case, such as `GZIP`, stops the
  start after the upgrade (R2).
- Rewording the retention warning takes a new record and a matching change to `BackupRetentionLong` (R4).

## Open points

- **O1.** Which cron syntax does `BACKUP_SCHEDULE` accept? R1 assumes the standard five-field syntax. The other
  answers are a six-field syntax with seconds, or five fields plus descriptors such as `@daily`. `storage-lead` decides.
  Affects R1.
- **O2.** What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset? The record assumes
  that an unset variable has the empty value and so stops the start under R1, R2, or R3. The other answer is a default
  value for each setting, which the record would then name. `storage-lead` decides. Affects the term **value**, R1, R2,
  and R3.
- **O3.** Which hosts are cluster hosts? The answers under consideration: host names that end in `.svc` or
  `.svc.cluster.local`, or a named set whose members are listed in one file in the repository. `storage-lead` decides
  with `sre-oncall`. Affects the term **cluster host** and R5.
- **O4.** Does any program, such as an alert rule, a dashboard, or a saved log query, match the text
  `configuration ok`? If one does, R6 stays as written. If none does, R6 is removed and the line becomes the code's
  choice. `sre-oncall` checks, and `storage-lead` decides. Affects R6.
- **O5.** Does R3 accept only decimal digits? R3 assumes it does, so `+30` and `30.0` stop the start. The other answer
  is to also accept a leading sign. `storage-lead` decides. Affects R3.
````

### Message to the user

I wrote the ADR to `docs/adr/0001-check-backup-configuration-before-connecting.md` with the status `Proposed`. It can't be accepted until @storage-lead answers O1–O5. Those cover the cron syntax, unset variables, which hosts count as inside the cluster, whether anything reads `configuration ok`, and whether `+30` is a valid retention value.

Some items from the notes are not in the record:

- **Wording of the `COMPRESSION` error** (the quoting, the `\t`/`\n` escaping and the remedy line): only people read these lines, so the exact wording is the code's choice. R2 requires only what the reader needs, which is the setting's name and the three accepted values. The current message already does that.
- **Run id and UTC timestamps on every log record**: these already have a home. `AGENTS.md` states them for every component and the `internal/log` test checks them, so the record doesn't repeat them.
- **Start warnings for an `S3_ENDPOINT` with a trailing slash and an empty `S3_REGION`** (requested by @sre-oncall): I left both out because each would cost code and a test and fix nothing. The S3 client already strips the slash. It also already stops the start on an empty region with `region must not be empty`, and nobody has ever set either value. If @sre-oncall still wants them now that the cost is clear, I'll add them as rules.

There are two places where I went beyond the notes:

- R5 requires the error to name `S3_ENDPOINT`. That matches how the other settings are handled, but nobody said it at the meeting.
- R5 matches the `http` scheme without regard to case, because URL schemes are case-insensitive.

Questions:

1. Does @sre-oncall approve R4, since `BackupRetentionLong` depends on it? For now the record lists them only as a participant.
2. Should I add a reading guide at `docs/adr/README.md` and a paragraph in `AGENTS.md`? This would commit the team to ending every commit message and pull request description that touches `internal/config` or the entry point with `Implements:`/`Defers:` trailers naming these rules. Without the guide, the rules still apply, but no change has to carry the trailers.
