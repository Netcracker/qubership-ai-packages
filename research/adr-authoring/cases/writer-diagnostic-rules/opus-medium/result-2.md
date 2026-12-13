### File: docs/adr/0001-check-backup-configuration-at-start.md

````markdown
# Check the backup job's settings during start, and stop the start when one is invalid

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: approves R1 to R7.
- SRE on call, `sre-oncall`: participant. Owns the Alertmanager rule `BackupRetentionLong`.

## Context

`example/pg-backup` is a Go job. Every night it dumps a PostgreSQL database and uploads the dump to an S3-compatible
bucket. The job is configured through environment variables, and `internal/config` reads and checks them. No decision
record exists yet.

An operator sees a bad setting only through the job's exit and its log. The error helps only if it names the variable
to fix.

Keeping dumps for a long time raises storage costs. The Alertmanager rule `BackupRetentionLong` matches the exact log
text `backup retention above 90 days`.

When `S3_ENDPOINT` uses plain `http://` to a host outside the cluster, the job sends the bucket credentials over the
network in clear text. The upload still succeeds, so nothing in the job's result shows the exposure.

## Decision

We will check the backup job's settings during start. A setting that fails a check stops the start with exit code 2,
and the error names the setting at fault.

### Terms

- **start**: the part of a run before the job opens its first network connection, to the database, to the bucket, or
  to any other host.
- **stops the start**: the process exits during start. `internal/config` meets this by returning an error, and the
  job's entry point turns that error into the exit.
- **valid cron expression**: five fields separated by whitespace (minute, hour, day of month, month, day of week), in
  the syntax of crontab(5).
- **cluster host**: a host name that ends with `<cluster host suffix>`.

### Rules

#### Exit code

- **R1** (`main`). When a setting stops the start, the process exits with exit code 2.

#### `BACKUP_SCHEDULE`

- **R2** (`internal/config`). A value of `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and
  the error names `BACKUP_SCHEDULE`.

#### `COMPRESSION`

- **R3** (`internal/config`). Any value of `COMPRESSION` other than exactly `gzip`, `zstd`, or `none` stops the start.
  The error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.

#### `BACKUP_RETENTION_DAYS`

- **R4** (`internal/config`). A value of `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the
  start. The error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`internal/config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning
  record during start whose message is exactly `backup retention above 90 days`.

#### `S3_ENDPOINT`

- **R6** (`internal/config`). An `S3_ENDPOINT` whose URL scheme is `http`, in any letter case, and whose host is not a
  cluster host stops the start.

#### Successful check

- **R7** (`internal/config`). When no setting stops the start, the job logs a record with the message
  `configuration ok` during start.

### Justification

An operator fixes a bad setting faster when the job stops before it touches the database or the bucket, and the error
names the variable to change (R2, R3, R4). A fixed exit code lets the scheduler and the operator tell a configuration
error apart from a failed dump or upload (R1). Where the accepted values form a small set or a range, the error lists
them, so that the operator does not have to look them up (R3, R4).

Long retention raises storage costs without stopping the backup, so it gets a warning instead of a stop. The
Alertmanager rule `BackupRetentionLong` matches the warning text, so the text is part of the job's interface (R5).

A plain `http` endpoint outside the cluster exposes the bucket credentials, and a successful upload hides it. A warning
would go unread, so the job stops the start (R6).

### Alternatives considered

- **A1. Log a warning for an `http` endpoint outside the cluster, and go on with the upload.** Rejected by R6: the
  upload succeeds, so nobody acts on the warning while the credentials cross the network in clear text.
- **A2. Check each setting only when the code first uses it, such as `COMPRESSION` when the dump is compressed.**
  Rejected by R2, R3, and R4: the job would connect to the database and dump it before it stopped on a bad setting.

## Consequences

Negative:

- An installation that uploads over plain `http` to a host that is not a cluster host stops the start after the
  upgrade, until its operator moves `S3_ENDPOINT` to `https` (R6).

## Open points

- **O1.** Which host names are cluster hosts (R6)? Answers under consideration: a host name that ends with `.svc` or
  `.svc.cluster.local`; or a named set `cluster-hosts` kept in one file in the repository. `storage-lead` decides.
- **O2.** The term **valid cron expression** assumes the five-field syntax of crontab(5) (R2). The other answer under
  consideration is every expression that the job's scheduler library accepts, such as a sixth field for seconds or
  `@daily`. `storage-lead` decides.
- **O3.** What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset (R2, R3, R4)? Answers
  under consideration: an unset setting stops the start, as an invalid value does; or it takes a default that this
  record names. `storage-lead` decides.
- **O4.** Does any program, such as an alert, a log query, or a deployment check, match the text `configuration ok`
  (R7)? If one does, R7 stays as written. If none does, the text is the code's choice, and R7 is removed. `sre-oncall`
  checks the alerts and log queries, and `storage-lead` decides.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-backup-configuration-at-start.md` with status `Proposed`. There are no other ADRs in the repository, so this is ADR 0001. Open points O1 to O4 must be answered before it can be `Accepted`.

**Left out of the record on purpose:**
- **How the `COMPRESSION` error is worded:** the single quotes, the `\t` and `\n` escaping, and the remedy line "set COMPRESSION to one of gzip, zstd, none". No program reads these lines, so they're up to the code. R3 keeps the part that matters: the error names the setting and lists the three values.
- **Run id and UTC timestamps on every log record:** `AGENTS.md` already requires these for every component, and a test in `internal/log` checks them. A record about one feature shouldn't repeat that.
- **@sre-oncall's two requested start warnings:**
  - A trailing slash on `S3_ENDPOINT`: the S3 client already strips the slash, and nobody has ever set one.
  - An empty `S3_REGION`: the S3 client already stops the start with `region must not be empty`, and nobody has set it empty either.

  Each warning would add code, a test, and a check on every change, to catch a mistake that does no harm or that the client already reports. If @storage-lead wants them anyway, tell me and I'll add them as rules.

**Questions:**
1. What does @sre-oncall approve? For now they're listed as a participant only. They might, for example, approve R5, since their alert depends on it.
2. Should the error for R6 name `S3_ENDPOINT`, as R2 to R4 do for their settings? The notes say only that the job refuses to start.
3. Should I add a reading guide (`docs/adr/README.md`) and a paragraph in `AGENTS.md` pointing to it? That would mean every change to code under the paths the guide maps must end its commit message and pull request description with `Implements:` and `Defers:` lines naming the rules it covers. Without a guide, the records still apply, but nobody is required to add those lines.
4. The open points in the record: which hosts count as inside the cluster (O1), which cron syntax is valid (O2), what an unset setting does (O3), and whether anything reads `configuration ok` (O4).
