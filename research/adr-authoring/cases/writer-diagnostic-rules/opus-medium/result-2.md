### File: docs/adr/0001-check-settings-before-the-backup-job-connects.md

````markdown
# Check every setting before the backup job connects to anything

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. It reads its
settings in `internal/config`.

The Alertmanager rule `BackupRetentionLong` matches the exact text of the job's warning about long retention. If the
text changed, the alert would stop firing.

## Decision

We will check every setting of the backup job before the job connects to anything, stop the start when a setting is not
acceptable, and log the outcome of the checks.

### Terms

- **setting**: an environment variable that configures the backup job, such as `COMPRESSION`.
- **stops the start**: the job process exits before it opens a network connection. Code below the entry point meets a
  rule that stops the start by returning an error to the entry point.
- **valid cron expression**: an expression in `<cron syntax>` (O1).
- **cluster host**: a host that meets `<test for a cluster host>` (O2).

### Rules

#### Order and exit code

- **R1** (`config`, `main`). The job checks every setting before it opens a network connection.
- **R2** (`main`). A setting that fails its check stops the start with exit code 2.

#### Checks of single settings

- **R3** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start with an error that names
  `BACKUP_SCHEDULE`.
- **R4** (`config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start with an error that names
  `COMPRESSION` and lists the three accepted values.
- **R5** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the start with an error
  that names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R6** (`config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning at start with
  the exact text `backup retention above 90 days`, and the value does not stop the start.
- **R7** (`config`). An `S3_ENDPOINT` with the scheme `http` and a host that is not a cluster host stops the start with
  an error that names `S3_ENDPOINT`.

#### Successful check

- **R8** (`config`). When every setting passes its check, the job logs `configuration ok` before it opens a network
  connection.

### Justification

Over plain HTTP, the credentials would cross the network in clear text. The upload would still succeed, so nobody would
notice, and a warning would be easy to miss (R7).

Retention above 90 days is allowed but raises storage costs, so the job warns about it and continues (R6).

## Consequences

Negative:

- An installation whose `S3_ENDPOINT` uses plain HTTP to a host that is not a cluster host makes no backups until its
  operator changes the endpoint (R7). In return, the job never sends its credentials to such a host in clear text.

## Open points

- **O1.** Which cron syntax does `BACKUP_SCHEDULE` accept: five fields only, or also a seconds field or shortcuts such as
  `@daily`? @storage-lead decides. Affects R3.
- **O2.** How does the job recognize a cluster host: by a DNS suffix, or by a list of hosts kept in the repository?
  @storage-lead decides, with @sre-oncall. Affects R7.
- **O3.** Does an unset `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, or `S3_ENDPOINT` stop the start, or
  does the job use a default, and which one? @storage-lead decides. Affects R3, R4, R5, R6, and R7.
- **O4.** Does the error about a plain HTTP endpoint have to name `S3_ENDPOINT`? The record assumes that it does, as the
  errors for the other settings do. @storage-lead decides. Affects R7.
- **O5.** Does any program, such as an alert or a log query, match the text `configuration ok`? If one does, the exact
  text stays in the rule. If none does, the rule drops the exact text, or the whole rule goes if operators do not need
  the line. @storage-lead decides, after @sre-oncall checks the alerts and log queries. Affects R8.
````

### Message to the user

I drafted the ADR as `docs/adr/0001-check-settings-before-the-backup-job-connects.md`, the first record in the repository. Its status is `Proposed`, because five questions must be answered before it can be accepted.

**Questions for @storage-lead**

1. Which cron syntax does `BACKUP_SCHEDULE` accept: five fields only, or also a seconds field or `@daily`? (ADR-0001 O1)
2. What counts as a host inside the cluster for a plain `http://` endpoint: a DNS suffix, or a list of hosts? (ADR-0001 O2)
3. What happens when one of the checked settings is unset: does the job stop, or use a default? (ADR-0001 O3)
4. Should the error for a plain `http://` endpoint name `S3_ENDPOINT`? The notes don't say. I assumed yes. (ADR-0001 O4)
5. Does anything read the `configuration ok` line? @sre-oncall could check the alerts and log queries. I kept the exact text until you know. (ADR-0001 O5)

**What I left out of the notes**

- **Error wording for `COMPRESSION`:** the quotes, the `\t` and `\n` escaping, and the remedy line belong in the code, since only people read them. ADR-0001 R4 requires the error to name the setting and list the three values. The retention warning keeps its exact text in ADR-0001 R6 because `BackupRetentionLong` matches it.
- **Run id and UTC timestamps:** `AGENTS.md` already requires both for every component, and a test in `internal/log` checks them.
- **Warning for a trailing slash in `S3_ENDPOINT`:** the S3 client strips the slash, and nobody has ever set one, so the warning would cost code and a test for no gain.
- **Warning for an empty `S3_REGION`:** the S3 client already stops the start with `region must not be empty`, and nobody has set it empty.

If @sre-oncall still wants either warning after reading these reasons, tell me and I'll add it.

**Please check**

- I couldn't read the code, so the layer tags are my guess: `config` stands for `internal/config`, and `main` for the job's entry point.
- The record has no Confirmation section because I know of no existing tests for these rules. Add entries as the tests land.
