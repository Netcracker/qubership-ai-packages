### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job configuration before the job connects to any other system

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Storage lead, `storage-lead`: owns the job and approves R1 to R7.
- SRE on call, `sre-oncall`: approves R5, whose text an Alertmanager rule matches.

## Context

The repository builds `pg-backup`, a Go job that dumps a PostgreSQL database every night and uploads the dump to an
S3-compatible bucket. The job reads and checks its configuration in `internal/config`.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`. Storage costs
climb with the retention period.

An `S3_ENDPOINT` with plain `http://` sends the credentials over the network in clear text. The upload still succeeds,
so nothing shows the operator that the credentials were exposed.

The S3 client strips a trailing slash from `S3_ENDPOINT`. It also stops the start with `region must not be empty` when
`S3_REGION` is empty. Nobody has set either value in a way that triggers these cases.

## Decision

We will check every setting of the backup job before it connects to any other system, stop the start on a setting that
is invalid or unsafe, and warn about a retention period that costs more than usual.

### Terms

- **setting**: a variable that the job reads in `internal/config` at start.
- **other system**: any host that the job reaches over the network, including the PostgreSQL server and the host in
  `S3_ENDPOINT`.
- **stops the start**: the process exits with code 2 before it connects to any other system. A configuration parser
  meets it by returning an error that the entry point turns into that exit.
- **in-cluster host**: `<test for an in-cluster host>`, see O1.

### Rules

#### Order of the checks

- **R1** (`config`). The job checks every setting against every check of this record before it connects to any other
  system.

#### Values of settings

- **R2** (`config`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R3** (`config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 inclusive stops the
  start, and the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`config`). When `BACKUP_RETENTION_DAYS` is a whole number above 90, the job logs a warning whose message is
  exactly `backup retention above 90 days`. Any further detail goes into fields of the record, not into the message.
- **R6** (`config`). An `S3_ENDPOINT` value with the scheme `http` whose host is not an in-cluster host stops the start.

#### Result of the checks

- **R7** (`config`). When every setting passes every check of this record that stops the start, the job logs
  `configuration ok` before it connects to any other system.

### Implementation notes

Adds no requirement. Run the checks in `internal/config` as the first step of the entry point, and turn the returned
error into exit code 2 there. The existing wording of the `COMPRESSION` error, with the quoted value, the escaped tabs
and newlines, and the remedy line, may stay: people read these lines and no program does.

### Justification

An operator who gets an error that names the setting knows which variable to fix without reading the code (R2, R3, R4).
Checking everything first keeps a bad setting from surfacing after the job has already connected (R1).

The warning text stays as it is because `BackupRetentionLong` matches it (R5). The warning exists because storage costs
climb with the retention period (R5).

A plain `http://` endpoint outside the cluster exposes the credentials, and no failure tells anyone, so the job refuses
to start (R6).

### Alternatives considered

- **A1. Warn about a plain `http://` endpoint outside the cluster and continue.** Rejected by R6: the upload still
  succeeds, so nobody would notice the warning while the credentials cross the network in clear text.
- **A2. Warn at start when `S3_ENDPOINT` ends with a slash, or when `S3_REGION` is empty.** Left out without a rule.
  The S3 client strips the slash and stops the start on an empty region, and nobody has set either value in a way that
  triggers a warning, so the rules would cost a test and a check of every change for no observed case.

## Consequences

Negative:

- An installation that uploads over plain `http://` to a host that is not an in-cluster host stops at start (R6).
- The message of the retention warning cannot be reworded without changing the Alertmanager rule `BackupRetentionLong`
  (R5).

## Open points

- **O1.** What makes a host an in-cluster host? `storage-lead` decides. The candidates are a host name that ends in
  `.svc` or `.svc.cluster.local`, or a named list of hosts in one file of the repository. The answer fixes the term
  and the cases of R6.
- **O2.** Which cron dialect is a valid `BACKUP_SCHEDULE`? `storage-lead` decides. The candidates are the five-field
  form only, the five-field form with descriptors such as `@daily`, or a form with a seconds field. The answer fixes
  the cases of R2.
- **O3.** Does any program read the line `configuration ok`? `storage-lead` and `sre-oncall` decide. If a program
  reads it, R7 stays as written. If none does, R7 keeps the log line but no longer fixes its text.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-backup-configuration-before-connecting.md`. There was no earlier record, so I used the default location and number. The status is `Proposed` because three open points are unresolved. The Date heading is left out until the record is accepted.

**Open points that block acceptance**
- O1: What counts as a host "outside the cluster"? R6 holds a visible placeholder until `storage-lead` answers. I did not invent a test.
- O2: Which cron dialect is valid for `BACKUP_SCHEDULE`? The notes don't say.
- O3: Does anything read `configuration ok`? I kept the exact text in R7 until someone answers.

**Left out of the rules**
- **S3 warnings:** I left out the two start warnings that `sre-oncall` asked for, on an `S3_ENDPOINT` trailing slash and on an empty `S3_REGION`. The S3 client already handles both cases, and nobody has hit either one, so the rules would cost a test and a check on every change for no observed case. The record explains this under A2. If `sre-oncall` still wants them once that cost is clear, they become decisions and I'll add them.
- **Error wording:** I left out the exact text of the `COMPRESSION` error: the quoting, the escaping, and the remedy line. No program reads them, so they stay in the code. The contract in the rules is that each error names the setting and, where the values form a set, lists them.
- **Run id and UTC:** The rule that every log record carries the run id and a UTC timestamp is not in this record. `AGENTS.md` states it and a test in `internal/log` checks it, so restating it here would let the two copies drift.

**Assumptions to check**
- I listed `sre-oncall` as approver of R5 only, because an Alertmanager rule matches that text. Change this if you want them to approve more.
- R5 requires the message to be exactly `backup retention above 90 days`, with other detail in fields. The notes only say the text must stay. If the alert matches by substring, this is stricter than it needs to be.
- R6 doesn't say that its error names `S3_ENDPOINT`, because the notes don't say so either. Say if you want that added.

**Other**
- There is no Confirmation section, because no checks exist yet for these rules. Add entries as tests land in `internal/config`.
- The repository has no reading guide, so no change owes the `Implements` and `Defers` trailers. Adding a guide commits the team to those trailers on every change to code under the paths it maps. It also means a paragraph in `AGENTS.md`. Do you want me to add one?
