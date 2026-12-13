### File: docs/adr/0001-check-backup-job-settings-before-connecting.md

````markdown
# Check the backup job's settings before it connects, and stop the start on an invalid setting

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: decides and approves R1 to R7.
- SRE on call, `sre-oncall`: participant; maintains the Alertmanager rule `BackupRetentionLong`, which R6 serves.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. It reads its settings from environment variables, and `internal/config` reads and checks them. The team
discussed how the job checks these settings at a meeting on 2026-12-10.

An operator fixes a bad setting from the start error alone. Retention above 90 days makes storage costs climb. The
Alertmanager rule `BackupRetentionLong` matches the exact text of a log message. When `S3_ENDPOINT` uses plain `http://`,
the job sends the bucket credentials over the network in clear text, and the upload still succeeds.

## Decision

We will have the backup job check its settings before it opens any connection, stop the start on an invalid setting,
and log a warning at start for a retention that is valid but costly.

### Terms

- **start**: the part of a run before the job opens its first connection to the PostgreSQL database or to the bucket.
- **stops the start**: the job process exits during the start. `internal/config` meets this by returning an error, and
  the job's entry point exits on that error.
- **valid cron expression**: an expression that the cron parser the job schedules with accepts.
- **in-cluster host**: a host in `S3_ENDPOINT` whose name ends with `<in-cluster domain suffix>`.

### Rules

#### How a start stops

- **R1** (`main`). When a rule of this record stops the start, the job process exits with exit code 2.

#### Settings that stop the start

- **R2** (`config`). A `BACKUP_SCHEDULE` that is unset or is not a valid cron expression stops the start, and the error
  names `BACKUP_SCHEDULE`.
- **R3** (`config`). A `COMPRESSION` that is unset or has any value other than `gzip`, `zstd`, or `none` stops the
  start, and the error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` that is unset or is not a whole number from 1 to 365 stops the start, and
  the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`config`). An `S3_ENDPOINT` with the scheme `http` and a host that is not an in-cluster host stops the start.

#### Messages at start

- **R6** (`config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning during the
  start whose message contains the exact text `backup retention above 90 days`.
- **R7** (`config`). When none of R2 to R5 stops the start, the job logs the message `configuration ok` during the start.

### Implementation notes

Adds no requirement. Let `internal/config` return one error type for every setting that R2 to R5 reject, and let the
entry point map that error type to exit code 2 before it creates the PostgreSQL connection or the S3 client. The wording
of each error, how it quotes and escapes the value, and the remedy line under it stay in the code. People read these
lines, and no program matches them.

### Justification

An error that names the variable, and the accepted values or the range, lets the operator fix the setting without
reading the code (R2, R3, R4). Plain `http://` to a host outside the cluster sends the credentials in clear text, and the
upload still succeeds. Nothing else would show the problem, so the job stops the start (R5). Storage costs climb with
retention above 90 days. The Alertmanager rule `BackupRetentionLong` matches the warning text, so the text is a
published interface (R6).

### Alternatives considered

- **A1. Log a warning at start when `S3_ENDPOINT` uses `http://` to a host outside the cluster, and continue.** Rejected
  by R5: the upload succeeds, so nobody reads the warning, and the credentials have already gone out in clear text.

## Consequences

Negative:

- An installation whose `S3_ENDPOINT` uses `http://` to a host that is not an in-cluster host stops at start under R5
  until its operator switches it to `https://` or to an in-cluster host.
- The text that R6 fixes changes only together with the Alertmanager rule `BackupRetentionLong`.

## Open points

- **O1.** Which hosts count as in-cluster hosts? Answers under consideration: host names that end with a fixed suffix,
  such as `.svc.cluster.local`, or a named set of hosts kept in one file in the repository. Also open: whether an IP
  address can be an in-cluster host. `storage-lead` decides. Affects R5.
- **O2.** Does a program, such as an alert or a log query, match the text `configuration ok`? If one does, R7 stays. If
  none does, R7 goes, and the text belongs to the code. `storage-lead` decides, with `sre-oncall` checking the alert
  rules and log queries. Affects R7.
- **O3.** The record assumes that a valid cron expression is one that the job's own cron parser accepts. The other answer
  under consideration is the standard five-field syntax only, without descriptors such as `@daily`. `storage-lead`
  decides. Affects R2.
- **O4.** The record assumes that an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stops the start,
  like an invalid value. The other answer under consideration is a default value for each setting. `storage-lead`
  decides. Affects R2, R3, and R4.
````

### Message to the user

I wrote the record as `docs/adr/0001-check-backup-job-settings-before-connecting.md`. It's the first record in the repository, so I created `docs/adr/` as well. It stays `Proposed` until @storage-lead settles open points O1 to O4.

Four points from the notes have no rule:

- **Error wording.** The exact text (`invalid value for COMPRESSION: '<value>'`), the single quotes, the `\t` and `\n` escaping, and the remedy line belong in the code. No program reads those lines. R3 keeps what the error has to tell the operator: the setting's name and the three accepted values.
- **Run id and UTC timestamps.** These apply to every component, not just this job. `AGENTS.md` already requires them and the `internal/log` test checks them, so the record doesn't repeat them.
- **Warning when `S3_ENDPOINT` ends with a slash.** The S3 client already strips the slash, and nobody has ever set one. A rule would cost code, a test, and a check on every change without catching anything that would otherwise go unnoticed.
- **Warning when `S3_REGION` is empty.** The S3 client already stops the start with `region must not be empty`, and nobody has set it empty either.

If @sre-oncall still wants either warning now that the cost is clear, tell me and I'll add it as a rule.

Questions:

1. Should the error from R5 (plain `http://` to a host outside the cluster) name `S3_ENDPOINT`, like the errors in R2 to R4? The notes don't say, so I left it out.
2. Is @sre-oncall an approver, or only a participant? I listed them as a participant who maintains `BackupRetentionLong`.
3. Should I add a reading guide in `docs/adr/README.md`, plus a pointer in `AGENTS.md`? It would map the layer tags (`main`, `config`) to paths. It would also commit the team to ending every commit message and pull request description that touches that code with `Implements:` and `Defers:` trailers. Without the guide, the record still has numbered rules, but no change has to carry the trailers.
4. I don't know the path of the entry point. If it's not obviously `main`, tell me where it lives so I can name the layer correctly.
