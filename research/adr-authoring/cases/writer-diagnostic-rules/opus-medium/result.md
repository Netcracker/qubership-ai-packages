### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check every setting of the backup job before it connects, and stop the start on a bad one

## Status

Proposed

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. It reads its configuration from environment variables, and `internal/config` reads and checks them. The job's
owner, @storage-lead, settled how the job checks its configuration at a meeting on 2026-12-10 with @sre-oncall.

The retention setting, `BACKUP_RETENTION_DAYS`, drives storage costs, and the costs climb as retention grows.

The Alertmanager rule `BackupRetentionLong`, which @sre-oncall maintains outside this repository, matches the exact
text `backup retention above 90 days` in the job's log.

An `S3_ENDPOINT` with plain `http://` sends the bucket credentials over the network in clear text. The upload still
succeeds over plain `http://`, so nothing in the run shows that the credentials crossed the network unencrypted.

## Decision

We will check every setting of the backup job before it opens any connection, and stop the start with exit code 2
when a setting fails its check.

### Terms

- **setting**: an environment variable that the job reads its configuration from.
- **stops the start**: the process exits with exit code 2 before it opens a connection to PostgreSQL or to the S3
  bucket. `internal/config` meets this by returning an error, and the job's entry point turns that error into exit
  code 2.
- **in-cluster host**: a host that `<test for an in-cluster host>` accepts (O1).

### Rules

#### Order of the checks

- **R1** (`internal/config`, `entry point`). A setting that fails its check stops the start. The job opens no
  connection to PostgreSQL or to the S3 bucket until every setting has passed its check.

#### Values of the settings

- **R2** (`internal/config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error
  names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none`, compared case-sensitively, stops
  the start, and the error names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`internal/config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365, both included,
  stops the start, and the error names `BACKUP_RETENTION_DAYS` and the range from 1 to 365.
- **R5** (`internal/config`). An `S3_ENDPOINT` with the scheme `http` and a host that is not an in-cluster host stops
  the start.

#### Messages at start

- **R6** (`internal/config`). A `BACKUP_RETENTION_DAYS` above 90 makes the job log a warning before it opens any
  connection, and the start continues.
- **R7** (`internal/config`). The message of the warning that R6 requires contains the exact text
  `backup retention above 90 days`.
- **R8** (`internal/config`). When every setting passes its check, the job logs `configuration ok` before it opens
  any connection.

### Implementation notes

Adds no requirement. Keep every check in `internal/config`, and let it return one error that the entry point maps to
exit code 2, so the entry point holds no knowledge of individual settings. The wording, quoting, and escaping of an
error, and any remedy line under it, are the code's choice as long as the error names what R2, R3, and R4 require.

### Justification

An operator who reads the error learns which variable to fix, and for `COMPRESSION` and `BACKUP_RETENTION_DAYS`, which
values it accepts (R2, R3, R4). Clear-text credentials to a host outside the cluster are a security hole that no
failed upload would reveal, so the job stops the start instead (R5). Retention above 90 days raises storage costs
without making a run fail, so the job warns and continues (R6). `BackupRetentionLong` matches the warning text, and a
change to the text would silence that alert without any error (R7).

### Alternatives considered

- **A1. Log a warning for an `S3_ENDPOINT` with plain `http://` to a host outside the cluster, and continue the
  start.** Rejected by R5. The upload succeeds over plain `http://`, so a warning would be the only sign that the
  credentials went over the network in clear text.
- **A2. Check a setting only when the code that uses it first reads it, such as `COMPRESSION` at the upload.**
  Rejected by R1. A bad setting would then fail the run after the job had connected and started work.

## Consequences

Negative:

- An installation whose `S3_ENDPOINT` uses plain `http://` to a host that is not an in-cluster host stops the start
  after the upgrade (R5). Its operator has to switch the endpoint to `https://` before the next nightly run. This buys
  credentials that never cross the network in clear text.
- An installation whose `BACKUP_RETENTION_DAYS`, `COMPRESSION`, or `BACKUP_SCHEDULE` the code accepts before this
  change but R2, R3, or R4 rejects stops the start after the upgrade.

## Open points

- **O1.** Which hosts count as in-cluster hosts for R5? The answers under consideration are a host name test, such as
  a host that ends in `.svc` or `.svc.cluster.local`, and a named set, such as `in-cluster-hosts`, whose members sit
  in one file in the repository. @storage-lead decides. Affects R5.
- **O2.** Does an unset or empty `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stop the start, or does
  a default apply? R2, R3, and R4 are written on the assumption that an unset or empty value fails the check like any
  other invalid value. @storage-lead decides. Affects R2, R3, and R4.
- **O3.** Which cron syntax does R2 accept as valid: only the five-field syntax, or also a sixth field for seconds and
  descriptors such as `@daily`? @storage-lead decides. Affects R2.
- **O4.** Does any program, such as an Alertmanager rule or a dashboard, match the line `configuration ok`? If one
  does, R8 stays. If none does, R8 is removed and the line becomes the code's choice. @sre-oncall checks.
  Affects R8.
````

### Message to the user

I wrote ADR-0001 in `docs/adr/`, the default location since the repository has no records yet. Its status is `Proposed`. Four open points block acceptance: O1 (which hosts count as in the cluster for the `http://` check), O2 (whether an unset setting stops the start or gets a default), O3 (which cron syntax counts as valid), and O4 (whether anything reads `configuration ok`). @storage-lead decides O1–O3, and @sre-oncall can answer O4.

Some things from the notes are not in the record:

- **Error wording.** The notes describe the current format: the value in single quotes, `\t` and `\n` escaped, and the "set COMPRESSION to one of gzip, zstd, none" remedy line. Only people read these lines, so the record requires only what the error has to show: the setting and the accepted values. The wording stays the code's choice. If you want the format fixed in the record anyway, tell me and I'll add it as a rule.
- **Run id and UTC timestamps in every log record.** `AGENTS.md` already requires this for every component, and the test in `internal/log` checks it. A record about one feature shouldn't repeat it.
- **Start warnings for an `S3_ENDPOINT` ending in a slash and for an empty `S3_REGION`.** @sre-oncall asked for these, but I left them out. The S3 client already strips the slash and already stops the start with `region must not be empty`. Nobody has ever set either value. Each warning would still need code, a test, and a review of every change, and it would catch nothing that goes unnoticed today. If you still want them, I'll add them as rules.

Some notes on choices I made:

- R7 requires the warning to *contain* `backup retention above 90 days`, because the notes say the Alertmanager rule matches that exact text. If `BackupRetentionLong` compares the whole log message instead, R7 needs to fix the whole message. Can you confirm which one it does?
- R3 compares `COMPRESSION` case-sensitively, so `GZIP` stops the start. That is how I read "anything else" in the notes.

Questions:

1. The notes say plain `http://` to a host outside the cluster should stop the start. They don't say the error must name `S3_ENDPOINT`, as the other checks do. Should R5 require that?
2. Do you want a reading guide (`docs/adr/README.md`) that maps the code paths to layers? With a guide, every change to code under those paths would have to end its commit message and pull request description with `Implements:` and `Defers:` trailers that name the rules it brings. Without one, the record still has numbered rules, and no change owes the trailers. I tagged the rules with `internal/config` and `entry point` because the repository has no layer names yet.
