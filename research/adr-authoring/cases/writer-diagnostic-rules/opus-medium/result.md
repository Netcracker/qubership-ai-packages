### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it connects, and stop the start on a bad one

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: decides and approves R1 to R8.
- On-call SRE, `sre-oncall`: took part in the meeting of 2026-12-10.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. It reads its configuration from environment variables, and `internal/config` reads and checks them.

An operator who sets a bad value has to learn which variable to fix. Some values can't be recovered at run time: a
schedule the job can't parse, an unknown compression, or a retention outside the range the job supports.

Storage costs grow with the retention period. The Alertmanager rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days` in the job's log.

An `S3_ENDPOINT` with a plain `http://` scheme sends the bucket credentials over the network in clear text. The upload
still succeeds, so nothing in the job's results shows the exposure.

## Decision

We will have the backup job check every setting before it opens any connection. A bad setting stops the start with exit
code 2 and an error that names the setting.

### Terms

- **setting**: an environment variable that `internal/config` reads.
- **stops the start**: the process exits before it opens a connection to PostgreSQL or to the bucket. `internal/config`
  meets this by returning an error.
- **valid cron expression**: an expression that the cron parser used to schedule the job's runs accepts.
- **in-cluster host**: a host that `<test that identifies a host inside the cluster>` accepts.

### Rules

#### When the checks run

- **R1** (`main`, `internal/config`). The job checks every setting before it opens a connection to PostgreSQL or to the
  bucket.
- **R2** (`main`). When the start stops because a setting fails a check, the process exits with code 2.

#### Checks of the settings

- **R3** (`internal/config`). A `BACKUP_SCHEDULE` that is set to anything other than a valid cron expression stops the
  start, and the error names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). A `COMPRESSION` that is set to a value other than `gzip`, `zstd`, or `none` stops the
  start, and the error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R5** (`internal/config`). A `BACKUP_RETENTION_DAYS` that is set to anything other than a whole number from 1 to 365
  stops the start, and the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R6** (`internal/config`). An `S3_ENDPOINT` whose scheme is `http` and whose host is not an in-cluster host stops the
  start, and the error names `S3_ENDPOINT`.

#### Log records at start

- **R7** (`internal/config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning at
  start whose message is `backup retention above 90 days`.
- **R8** (`main`). When every setting passes its checks, the job logs `configuration ok` before it opens a connection to
  PostgreSQL or to the bucket.

### Implementation notes

Adds no requirement. Let `internal/config` return one error type for a failed check, and let the entry point map that
type to exit code 2. Check `BACKUP_SCHEDULE` with the same parser that schedules the runs, so that the check and the
scheduler accept the same expressions.

### Justification

Running every check before the first connection means a bad setting can't half-run a backup, and the operator sees the
failure when the job starts (R1, R2). Each error names its setting, because the operator has to know which variable to
fix. Where the accepted values form a set or a range, the error gives it, so the operator can fix the value without
reading the code (R3, R4, R5).

A plain `http://` endpoint outside the cluster exposes the bucket credentials. A warning wouldn't be enough: the upload
still succeeds, so nobody would read the warning (R6).

A retention above 90 days is valid, but it raises storage costs, so the job warns instead of stopping. The message text
is fixed because `BackupRetentionLong` matches it (R7).

### Alternatives considered

- **A1. Log a warning for an `http://` endpoint outside the cluster and continue.** Rejected by R6: the upload succeeds,
  so nobody notices the warning, and the credentials keep going over the network in clear text.

## Consequences

Negative:

- An installation that reaches a bucket outside the cluster through a plain `http://` endpoint stops starting once R6
  lands, and has to switch to `https://`.
- The message of R7 can't be reworded without changing the Alertmanager rule `BackupRetentionLong` in the same change.

## Open points

- **O1.** Which hosts count as in-cluster hosts? The options are host names that end in `.svc` or `.svc.cluster.local`,
  or a named set `in-cluster-hosts` with its members kept in one file in the repository. `storage-lead` decides. Affects
  R6.
- **O2.** R6 assumes that the error for a refused `S3_ENDPOINT` names `S3_ENDPOINT`, just as the errors of R3 to R5 name
  their settings. The meeting didn't say. `storage-lead` confirms or drops that part. Affects R6.
- **O3.** The term "valid cron expression" assumes that the job schedules its own runs with a cron parser, and that this
  parser's dialect sets which expressions are valid. If something else schedules the runs, such as a Kubernetes
  CronJob, the term needs another test. `storage-lead` decides. Affects R3.
- **O4.** What happens when `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` is unset? The options are that
  the start stops, or that the job uses a default that this record names. `storage-lead` decides. Affects R3, R4, and
  R5.
- **O5.** Does any program read the `configuration ok` line, such as a readiness check, a log alert, or a dashboard? If
  one does, R8 stays and the text is fixed. If none does, R8 is removed, and whether and how the job logs a successful
  check is left to the code. `storage-lead` decides, after checking with `sre-oncall`. Affects R8.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-backup-configuration-before-connecting.md`. The status is `Proposed` because five open points block acceptance:

- **O1:** which hosts count as "outside the cluster" for the `http://` check
- **O2:** whether the error for `S3_ENDPOINT` names the variable
- **O3:** which cron dialect `BACKUP_SCHEDULE` follows
- **O4:** what happens when a setting is unset
- **O5:** whether anything reads `configuration ok`

**Left out of the record on purpose:**
- **The exact wording of the `COMPRESSION` error** (single quotes, `\t` and `\n` escaping, the remedy line). The meeting confirmed that only people read these lines. So the record only requires what the reader needs: the setting and the three values (R4). The wording stays in the code and can change without a new ADR.
- **Run id and UTC timestamps on every log record.** These apply to every component, and `AGENTS.md` and the test in `internal/log` already cover them. Repeating them in this record would give the requirement a second home that can drift.
- **The warning for an `S3_ENDPOINT` ending in a slash.** The S3 client strips the slash and nobody has ever set one, so a rule would add code, a test, and a review check for every change with nothing to show for it.
- **The warning for an empty `S3_REGION`.** The S3 client already stops the start with `region must not be empty`, so a second check would only repeat it.

If @sre-oncall still wants either warning now that its cost is clear, tell me and I'll add it as a rule.

**Questions:**
1. Does @sre-oncall approve anything in this record, for example R7, which fixes the text that `BackupRetentionLong` matches? For now they're listed only as a participant.
2. The repository has no reading guide for its ADRs. Do you want me to add one in `docs/adr/README.md`, plus a paragraph in `AGENTS.md`? That would commit the team to ending every commit message and pull request description that changes the mapped code with `Implements:` and `Defers:` trailers that name the rules involved. Without a guide, the record still applies, and changes don't need the trailers.
