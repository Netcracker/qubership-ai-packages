### File: docs/adr/0001-stop-backup-start-on-bad-configuration.md

````markdown
# Stop the backup job's start on a bad setting, before it connects to anything

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Storage lead, `storage-lead`: owns the backup job and approves R1 to R7.
- SRE on call, `sre-oncall`: approves R6, the text that the Alertmanager rule `BackupRetentionLong` matches.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. `internal/config` reads and checks its settings.

Storage costs climb as `BACKUP_RETENTION_DAYS` grows. The Alertmanager rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days` in the job's log.

A plain `http://` `S3_ENDPOINT` sends the S3 credentials over the network in clear text. The upload still succeeds, so
nothing shows the operator that the credentials were exposed.

The meeting of 2026-12-10 also considered a warning for an `S3_ENDPOINT` that ends with a slash and a warning for an
empty `S3_REGION`. The S3 client strips the trailing slash, and nobody has set one. The S3 client already stops the
start with `region must not be empty`, and nobody has set the region empty.

## Decision

We will check the settings that the rules below constrain before the backup job connects to anything. A bad value stops
the start, a plain `http://` endpoint outside the cluster included, and a retention above 90 days gets a warning.

### Terms

- **stops the start**: the process exits with code 2. A function below the entry point meets it by returning an error
  that the entry point turns into that exit.
- **valid cron expression**: a string that `<cron syntax>` accepts (O1).
- **in-cluster host**: a host that `<in-cluster test>` accepts (O2).

### Rules

#### Checks before any connection

- **R1** (`internal/config`). The job checks each setting that R2 to R5 constrain before it connects to the database or
  to S3.

#### Values that stop the start

- **R2** (`internal/config`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the
  error names `BACKUP_SCHEDULE`.
- **R3** (`internal/config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error
  names `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`internal/config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start,
  and the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`internal/config`). An `S3_ENDPOINT` value with the scheme `http` and a host that is not an in-cluster host
  stops the start, and the error names `S3_ENDPOINT`.

#### Messages at start

- **R6** (`internal/config`). When a `BACKUP_RETENTION_DAYS` value passes R4 and is above 90, the job logs a warning
  record at start whose message is exactly `backup retention above 90 days`.
- **R7** (`internal/config`). When no check of R2 to R5 fails, the job logs the message `configuration ok` before it
  connects to the database or to S3.

### Implementation notes

Adds no requirement. Run every check in `internal/config` when the settings are loaded, and return the error to the
entry point. Classify the `S3_ENDPOINT` host from the URL text alone, so that the check needs no network access.

### Justification

An error that names the setting tells the operator which variable to fix (R2, R3, R4). The plain `http://` endpoint
stops the start because a warning would go unnoticed while the credentials crossed the network in clear text (R5). The
text of the retention warning stays fixed because `BackupRetentionLong` matches it, and the warning exists because
storage costs climb with retention (R6).

### Alternatives considered

- **A1. Log a warning for a plain `http://` `S3_ENDPOINT` outside the cluster and continue the start.** Rejected by R5:
  the upload succeeds, so nobody would notice the warning.
- **A2. Warn at start when `S3_ENDPOINT` ends with a slash or when `S3_REGION` is empty.** The S3 client strips the
  slash and stops the start on an empty region, and nobody has set either value.

## Consequences

Negative:

- An installation that uses a plain `http://` `S3_ENDPOINT` with a host that is not an in-cluster host does not start
  (R5).
- A `BACKUP_RETENTION_DAYS` above 90 logs the warning of R6 on every start.

## Open points

- **O1.** Which syntax counts as a valid cron expression for `BACKUP_SCHEDULE`? The answers under consideration are the
  standard five fields, five fields plus seconds, and either of those plus descriptors such as `@daily`.
  `storage-lead` decides. It affects R2.
- **O2.** What makes a host an in-cluster host? The answers under consideration are a name that ends in `.svc` or
  `.svc.cluster.local`, a name with no dot, or a named set kept in one file in the repository. `storage-lead` decides,
  with `sre-oncall`. It affects R5.
- **O3.** Does anything read the line `configuration ok`, such as an alert rule or a log query? `sre-oncall` checks, and
  `storage-lead` decides. If something reads it, R7 keeps the text. If nothing does, R7 requires only an informational
  record before the connection, and the text moves to the code.
````

### Message to the user

I wrote the ADR as a `Proposed` record. Three open points block acceptance, and I left the Date heading out until then.

**Questions**
- O1: Which cron syntax is valid for `BACKUP_SCHEDULE`? The notes don't say, so R2 has a placeholder.
- O2: What counts as a host "outside the cluster"? R5 has a placeholder until `storage-lead` picks a test.
- O3: Does anything read `configuration ok`? If you can find out, I'll close O3 and settle R7.
- Does the match in `BackupRetentionLong` need the whole message or only a substring? R6 requires the message to be exactly `backup retention above 90 days`, which satisfies both. If it is a substring match, the warning could also carry the retention value in its message.
- What does the job do when `COMPRESSION` is unset? The notes don't say, so R3 covers only values that are set.

**What I left out**
- **Wording of the `COMPRESSION` error:** the quoting, the escaped tabs and newlines, and the remedy line are left out. Only people read them, so the rules keep what the error must name: the setting and the three values. Tell me if you want the exact wording pinned.
- **Warnings for a trailing slash on `S3_ENDPOINT` and for an empty `S3_REGION`:** I left both out, because they are unlikely and cheap to ignore. The S3 client already strips the slash and already stops the start on an empty region. I recorded them as A2 so the question isn't reopened.
- **Run id and UTC timestamps:** `AGENTS.md` already requires them, and a test in `internal/log` checks them, so this record doesn't restate them.

**Assumptions to confirm**
- `sre-oncall` approves R6.
- The R5 error names `S3_ENDPOINT`, as the other errors name their settings.
- The checks and the warnings live in `internal/config`. There is no reading guide yet, so I used that path as the layer tag.
- An empty `S3_REGION` is stopped by the S3 client, not by these checks. Its exit code may therefore not be 2.

**Guide and tests**
- I didn't add a `docs/adr/README.md` guide. A guide commits the team to ending every change's commit message and pull request description with the `Implements` and `Defers` trailers. Do you want one?
- The record has no **Confirmation** section yet, because I don't know of any tests for these checks.
