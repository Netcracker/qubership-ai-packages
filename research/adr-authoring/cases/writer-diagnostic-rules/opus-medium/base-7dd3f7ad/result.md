### File: docs/adr/0001-check-backup-job-settings-before-connecting.md

````markdown
# Check every setting of the backup job before it connects, and stop the start on a bad one

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the backup job, `storage-lead`: decides, and approves R1 to R8.
- Site reliability on-call, `sre-oncall`: took part in the meeting of 2026-12-10, and owns the Alertmanager rule
  `BackupRetentionLong` that R6 keeps working.

## Context

`example/pg-backup` is a Go job that dumps a PostgreSQL database every night and uploads the dump to an S3-compatible
bucket. The job reads and checks its configuration in `internal/config`. The repository has no reading guide, so the
layer tags in this record use `config` for `internal/config` and `main` for the entry point of the job.

The rules come from a meeting on 2026-12-10, where `storage-lead` and `sre-oncall` discussed how the job checks its
configuration.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`. Storage costs
grow with the retention period.

The S3 client removes a trailing slash from the endpoint. It also stops the start with the error
`region must not be empty` when `S3_REGION` is empty.

A dump uploaded over plain `http://` sends the credentials across the network in clear text, and the upload still
succeeds. Nothing in the job's normal output shows the exposure.

## Decision

We will check every setting of the backup job before the job opens any network connection, and a setting that fails a
check stops the start with exit code 2.

### Terms

- **setting**: an environment variable that `internal/config` reads.
- **network connection**: a connection to PostgreSQL, to the S3 endpoint, or to any other host.
- **stops the start**: the process exits before it opens any network connection. `internal/config` meets this by
  returning an error, and the entry point turns that error into the exit.
- **cron expression**: a string in the five-field cron syntax: minute, hour, day of month, month, and day of week.
- **whole number**: a string made only of the ASCII digits `0` to `9`, with at least one digit.
- **cluster host**: a host that passes `<cluster host test>`.

### Rules

#### Order and outcome

- **R1** (`main`). When a setting stops the start under R3, R4, R5, or R7, the process exits with code 2.
- **R2** (`config`, `main`). The job finishes checking every setting before it opens any network connection.

#### `BACKUP_SCHEDULE`

- **R3** (`config`). A `BACKUP_SCHEDULE` that is not a cron expression stops the start, and the error message contains
  `BACKUP_SCHEDULE`.

#### `COMPRESSION`

- **R4** (`config`). A `COMPRESSION` other than exactly `gzip`, `zstd`, or `none` stops the start, and the error message
  contains `COMPRESSION`, `gzip`, `zstd`, and `none`.

#### `BACKUP_RETENTION_DAYS`

- **R5** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the start, and the error
  message contains `BACKUP_RETENTION_DAYS`, `1`, and `365`.
- **R6** (`config`). When `BACKUP_RETENTION_DAYS` is a whole number from 91 to 365, the job logs a record at warning
  level with the message `backup retention above 90 days` during the start, and the start continues.

#### `S3_ENDPOINT`

- **R7** (`config`). An `S3_ENDPOINT` with the scheme `http` stops the start when its host is not a cluster host.

#### A passing configuration

- **R8** (`config`). When every setting passes its checks, the job logs the message `configuration ok` before it opens
  any network connection.

### Implementation notes

Adds no requirement. Keep every check in `internal/config`, and let it return an error that names the setting at fault.
The entry point then maps any such error to exit code 2. Error messages that only people read can be worded freely
within R3, R4, and R5. For a setting whose fix is something other than undoing the input, add a line that names the
fix, such as `set COMPRESSION to one of gzip, zstd, none`.

### Justification

An operator who reads the error knows which variable to fix (R3, R4, R5). An operator who has to choose a new value also
sees the allowed values or the allowed range (R4, R5). Retention above 90 days makes storage costs climb. The warning
reports this, and `BackupRetentionLong` matches its exact text, so the text is part of the contract (R6). Plain `http://`
to a host outside the cluster sends the credentials in clear text, and the upload still succeeds, so the start has to
stop for anyone to notice (R7).

### Alternatives considered

- **A1. Reword the warning for a retention above 90 days.** Rejected by R6: the Alertmanager rule `BackupRetentionLong`
  matches the exact text and would stop firing.
- **A2. Accept `http://` to any host, or log a warning and continue.** Rejected by R7: the upload succeeds either way,
  so the credentials would cross the network in clear text with nothing to stop it.

## Consequences

Negative:

- An installation that uploads over `http://` to a host that is not a cluster host stops starting after the upgrade
  that brings R7, and has to switch to `https://`.
- An installation whose `COMPRESSION` differs from the three values only in case, such as `GZIP`, stops starting after
  the upgrade that brings R4.

## Open points

- **O1.** Which hosts count as cluster hosts in R7? Candidates: host names that end in `.svc` or `.svc.cluster.local`;
  those names plus private IP addresses; or a named set such as `cluster-hosts`, with its members in one file of the
  repository. `storage-lead` decides. Affects R7 and the term **cluster host**.
- **O2.** The term **whole number** assumes digits only, so `+30`, ` 30`, and `30.0` stop the start, and `030` is 30.
  `storage-lead` confirms or changes this. Affects R5 and R6.
- **O3.** The term **cron expression** assumes the five-field syntax. Other candidates: a sixth field for seconds, or
  descriptors such as `@daily`. `storage-lead` decides. Affects R3.
- **O4.** The rules assume that an unset setting counts as an empty value, so an unset `BACKUP_SCHEDULE`, `COMPRESSION`,
  or `BACKUP_RETENTION_DAYS` stops the start. The alternative is a default value for each of them. `storage-lead`
  decides. Affects R3, R4, and R5.
- **O5.** Does anything read the log message `configuration ok`, such as a log query, an alert, or a dashboard? If
  something does, R8 stays. If nothing does, R8 is removed and the message becomes the implementer's choice.
  `storage-lead` decides, with `sre-oncall`. Affects R8.
- **O6.** `sre-oncall` asked for a start warning when `S3_ENDPOINT` ends with a slash. The S3 client removes the slash,
  and no installation has set one. The answers are a new rule for the warning, or **Alternatives considered** with the
  reason for declining it. `storage-lead` decides.
- **O7.** `sre-oncall` asked for a start warning when `S3_REGION` is empty. The S3 client already stops the start with
  `region must not be empty`, and no installation has set it empty. The answers are a new rule for the warning, or
  **Alternatives considered** with the reason for declining it. `storage-lead` decides.
````

### Message to the user

I wrote the record as `docs/adr/0001-check-backup-job-settings-before-connecting.md` with status `Proposed`. The repository has no other records, so it's number 0001 and uses the full template.

Some items from the meeting notes are not rules:

- **Error message wording:** the notes give the exact format (`invalid value for COMPRESSION: '<value>'`, single quotes, `\t` and `\n` escaped, plus the remedy line). No program reads these lines, so the format describes what the code does today and nobody needs to depend on it. The rules require only what the meeting decided: each error names the setting, and the `COMPRESSION` and `BACKUP_RETENTION_DAYS` errors also give the allowed values or the range.
- **`run_id` and UTC timestamps:** `AGENTS.md` already requires these for every component through `internal/log`, and a test checks them. A rule here would repeat that requirement in a second place.
- **The `BackupRetentionLong` warning text** is a rule (R6), because an alert matches it.

Seven open points block acceptance. Could you or `storage-lead` answer them?

1. **Cluster hosts (O1):** which hosts count as "in the cluster" for the `http://` check in R7? For example: names ending in `.svc.cluster.local`, private IP addresses too, or a list kept in a file?
2. **Retention number format (O2):** should `BACKUP_RETENTION_DAYS` accept digits only? I assumed yes, so `+30` and ` 30` stop the start.
3. **Cron syntax (O3):** five fields only, or also a seconds field or `@daily`?
4. **Unset settings (O4):** should an unset `BACKUP_SCHEDULE`, `COMPRESSION`, or `BACKUP_RETENTION_DAYS` stop the start, as I assumed, or fall back to a default?
5. **`configuration ok` (O5):** does any log query, alert, or dashboard read this line? If nothing does, I'll remove R8.
6. **Requests from `sre-oncall` (O6, O7):** the notes record the requests for warnings on a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION`, but not a decision on them. Did `storage-lead` decline them? If so, I'll move them to **Alternatives considered** with the reasons.

Two more questions:

- **Approval:** does `sre-oncall` approve any of the rules, or did they only take part? R6 protects their alert.
- **Reading guide:** the layer tags (`config`, `main`) are my own names, because the repository has no reading guide. Should I add one in `docs/adr/README.md`, plus a paragraph in `AGENTS.md`? That would commit the team to ending every commit message and pull request description that touches the mapped code with `Implements:` and `Defers:` trailers.
