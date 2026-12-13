### File: docs/adr/0001-backup-job-configuration-check.md

````markdown
# Check the backup job's settings before it connects, and stop the start on a bad one

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Storage lead, `storage-lead`: owns the backup job and approves R1 to R7.
- SRE on call, `sre-oncall`: approves R5, which the Alertmanager rule `BackupRetentionLong` depends on, and answers
  O2.

## Context

The repository holds `pg-backup`, a Go job that dumps a PostgreSQL database every night and uploads the dump to an
S3-compatible bucket. `internal/config` reads and checks the job's settings.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`.

A plain `http://` `S3_ENDPOINT` sends the S3 credentials over the network in clear text. The upload still succeeds, so
the misconfiguration produces no visible failure.

## Decision

We will check every setting of the backup job before it opens a connection, and we will stop the start when a setting
is invalid or when `S3_ENDPOINT` would send credentials in clear text outside the cluster.

### Terms

- **setting**: a configuration variable that `internal/config` reads.
- **stops the start**: the process exits with code 2. `internal/config` meets this by returning an error that the entry
  point turns into that exit.
- **connection**: a connection to the PostgreSQL database or to the S3 endpoint.
- **outside-cluster host**: any host that is not `<in-cluster host test>` (O1).

### Rules

#### When the checks run

- **R1** (`config`). The job completes every check of R2 to R6 before it opens a connection.

#### Invalid settings

- **R2** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R3** (`config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the start, and the error
  names `BACKUP_RETENTION_DAYS` and the range 1 to 365.

#### Retention warning

- **R5** (`config`). When `BACKUP_RETENTION_DAYS` is a whole number above 90 and at most 365, the job logs a warning at
  start whose message is exactly `backup retention above 90 days`.

#### Clear-text credentials

- **R6** (`config`). An `S3_ENDPOINT` with the scheme `http` and an outside-cluster host stops the start, and the error
  names `S3_ENDPOINT` (O3).

#### Result of the checks

- **R7** (`config`). When every check of R2 to R6 passes, the job logs `configuration ok` before it opens a connection
  (O2).

### Implementation notes

Adds no requirement. Run all checks in `internal/config`, in one pass at load time, and have the entry point call it
before it creates the database or S3 client. The error wording that the code uses today can stay. Only the content that
R2 to R4 and R6 name is required.

### Justification

An invalid setting is found at start, before the job holds a connection (R1, R2 to R4). The operator learns from the
error which variable to fix and which values are accepted (R2 to R4).

The `http` check covers a case that no failure would reveal, because the upload succeeds while the credentials cross the
network in clear text (R6).

The text of the retention warning is fixed because the Alertmanager rule `BackupRetentionLong` matches it (R5).

## Consequences

Negative:

- An installation that sets a plain `http://` `S3_ENDPOINT` with an outside-cluster host stops at start after this
  change (R6).
- The text of the warning in R5 cannot change without a new record and a matching change to the Alertmanager rule.

## Open points

- **O1.** What makes a host belong to the cluster: a domain suffix such as `.svc`, a list of names, or another test?
  `storage-lead` decides. It affects R6 and the term outside-cluster host.
- **O2.** Does anything read the line `configuration ok`, such as an alert, a dashboard, or a script? `sre-oncall`
  answers and `storage-lead` decides. If nothing reads it, the text moves to the code, and R7 states only that the job
  logs a record when every check passes, or is dropped. It affects R7.
- **O3.** The notes say only that the job refuses to start on this case. This record assumes that the error names
  `S3_ENDPOINT`, as the errors of R2 to R4 name their settings. `storage-lead` confirms. It affects R6.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-backup-job-configuration-check.md`. The repository has no records, so I used the default location, the number 0001, and the full template. The status is `Proposed`, and three open points block `Accepted`. I left out the Date heading, because it takes the acceptance date and not the meeting date.

Questions:

- **O1:** How do we tell a host inside the cluster from one outside it? R6 holds the placeholder `<in-cluster host test>` until `@storage-lead` answers.
- **O2:** Does anything read `configuration ok`? If nothing does, the text belongs in the code and R7 shrinks or goes.
- **O3:** Should the R6 error name `S3_ENDPOINT`? The notes don't say, so I assumed it should, as the other errors name their settings.
- **Approvers:** Is `@sre-oncall` an approver for R5 as I listed, or only consulted?
- **Reading guide:** Do you want a `README.md` guide in `docs/adr/`? It would map layers to paths and require `Implements` and `Defers` trailers on every change to the mapped code, so that is a team commitment. I did not add one. The layer tag `config` in the rules stands for `internal/config`.

What I left out of the rules:

- **Run id and UTC timestamps:** This holds for every component, and it already lives in `AGENTS.md` with a test in `internal/log`. A record about backup configuration should not restate it.
- **Error wording:** I didn't record the quotes, the `\t` and `\n` escaping, or the remedy line. People read these lines and no program matches them. Each rule requires only what the error names: the setting, plus the accepted values or range.
- **Trailing-slash warning for `S3_ENDPOINT`:** The S3 client strips the slash and nobody has set one, so a rule would cost more than it protects.
- **Empty-`S3_REGION` warning:** The S3 client already stops the start with `region must not be empty`, and nobody has set it empty. Say so if you still want either of these two, and I will add it as a decision.

Rules R2 to R4 and R6 come from the notes. For R5 I chose the message to be exactly `backup retention above 90 days`, which holds whether Alertmanager matches the whole message or a substring.
