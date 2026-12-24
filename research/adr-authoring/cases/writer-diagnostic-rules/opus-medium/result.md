### File: docs/adr/0001-check-configuration-before-connecting.md

````markdown
# Check the backup job's configuration before connecting, and stop the start on an invalid setting

## Status

Proposed

## Context

The backup job reads its settings from environment variables, dumps a PostgreSQL database every night, and uploads the
dump to an S3-compatible bucket.

With a plain `http://` value in `S3_ENDPOINT`, the job sends the S3 credentials in clear text. The upload still
succeeds, so nobody would notice the exposure.

Storage costs climb with the number of days that backups are kept. The Alertmanager rule `BackupRetentionLong`, which
the on-call SRE reported, matches the exact text `backup retention above 90 days`.

## Decision

We will check the backup job's configuration before the job opens any network connection. An invalid setting will stop
the start, and the job will log a warning for a long retention period and a confirmation when every check passes.

### Terms

- **setting**: an environment variable that configures the backup job.
- **stops the start**: the process exits before it opens a network connection. `internal/config` meets a rule with this
  outcome by returning an error to the entry point.
- **cluster host**: a host that meets `<cluster host test>`.

### Rules

#### Order and exit code

- **R1** (`internal/config`, `entry point`). The job completes every check that `internal/config` makes on a setting
  before it opens a network connection.
- **R2** (`entry point`). When a setting fails a check in `internal/config`, the job stops the start with exit code 2.

#### Invalid settings

- **R3** (`internal/config`). A `BACKUP_SCHEDULE` value that is not a valid cron expression stops the start, and the
  error names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error
  names `COMPRESSION` and lists the three accepted values.
- **R5** (`internal/config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start,
  and the error names `BACKUP_RETENTION_DAYS` and the accepted range.
- **R6** (`internal/config`). An `S3_ENDPOINT` value that combines the `http://` scheme with a host other than a cluster
  host stops the start.

#### Log records at start

- **R7** (`internal/config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a warning at
  start that contains the exact text `backup retention above 90 days`.
- **R8** (`internal/config`). When every setting passes the checks in `internal/config`, the job logs
  `configuration ok` before it opens a network connection.

## Consequences

Negative:

- One invalid setting prevents the backup from running until an operator corrects it (R2). This includes a job that
  could upload successfully over plain `http://` (R6). The team accepts the missed backup there to keep the credentials
  off the network in clear text.

## Open points

- **O1.** Which test identifies a cluster host? The meeting did not define "outside the cluster". Two proposed answers
  are a DNS suffix and a list of host names kept in a file in this repository. @storage-lead decides. Affects R6.
- **O2.** Does any program match the text `configuration ok`? If one does, R8 keeps the exact text. If none does, R8
  no longer needs to fix the wording, and @storage-lead decides whether to keep the log record at all. Affects R8.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-check-configuration-before-connecting.md`, the first record in the repository. Its status is `Proposed` because two open points block acceptance:

- **ADR-0001 O1:** How does the job recognize a host inside the cluster? The notes don't say, so the definition of "cluster host" holds the placeholder `<cluster host test>`. A DNS suffix and a list of host names are my suggestions, not options from the meeting.
- **ADR-0001 O2:** Does anything read the `configuration ok` line? I kept the exact text in ADR-0001 R8 until someone checks the alerts, dashboards, and scripts.

I left these items from the notes out of the record:

- **Error wording:** The quotes, the `\t` and `\n` escaping, and the remedy line belong in the code, since only people read them. The record keeps what the `COMPRESSION` error must tell the operator: the setting and its three values. The retention warning keeps its exact text because `BackupRetentionLong` matches it.
- **Run id and UTC timestamps:** `AGENTS.md` already requires both for every component, and a test in `internal/log` checks them.
- **Warning for a trailing slash in `S3_ENDPOINT`:** The S3 client strips the slash, and nobody has ever set one. The warning would cost code and a test without preventing a failure.
- **Warning for an empty `S3_REGION`:** The S3 client already stops the start with `region must not be empty`, and nobody has set it empty.

If you or @sre-oncall still want either warning, tell me and I'll add a rule for it.

The notes also leave three smaller questions open:

1. What happens when a setting is unset: does the job use a default or stop the start? The rules cover only values that are set.
2. Should the error for a refused `S3_ENDPOINT` name the setting, as the other errors do? The notes only say that the job refuses to start. I recommend adding it to ADR-0001 R6.
3. Which cron syntax is valid for `BACKUP_SCHEDULE`: five fields only, or also forms such as `@daily`? ADR-0001 R3 says only "a valid cron expression", as the notes do.

I had no access to the code, so please check the layer tags. `entry point` stands for the package that sets the exit code, and I assumed that `internal/config` writes the two log records. The record has no **Confirmation** section because I don't know of any tests for these rules. Add them there as they land.
