### File: docs/adr/0001-backup-job-checks-configuration-before-connecting.md

````markdown
# The backup job checks its configuration before it connects and stops the start on a bad setting

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Storage lead, `storage-lead`: owns the job and approves R1 to R9.
- SRE on call, `sre-oncall`: approves R6, because the Alertmanager rule `BackupRetentionLong` matches its text.

## Context

The job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. The job reads and
checks its configuration in `internal/config`.

The Alertmanager rule `BackupRetentionLong` matches the exact text `backup retention above 90 days`. The warning
exists because storage costs climb with the retention period.

The upload to a plain `http://` endpoint succeeds. Credentials sent to such an endpoint cross the network in clear
text, and nothing in the job's output shows it.

No program is known to read the start errors, and nobody at the meeting knew whether any program reads the
`configuration ok` line.

## Decision

We will check every setting of the backup job before the job connects to anything, and we will stop the start, with
exit code 2, on a setting that fails a check.

### Terms

- **stops the start**: the process exits before it connects. A parser or loader in `internal/config` meets this by
  returning an error that the entry point turns into the exit.
- **connects**: opens a network connection to PostgreSQL or to the S3-compatible endpoint.
- **cluster-hosts**: the hosts listed in `<file path of the cluster-hosts list>`. R9 states what a host needs to be
  listed.

### Rules

#### Checking and stopping

- **R1** (`config`). The job checks every setting it reads, and it connects only after every check has passed.
- **R2** (`config`). Every stop of the start that R3 to R7 require exits with code 2 and prints an error that names the
  setting at fault.

#### Checks per setting

- **R3** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start.
- **R4** (`config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start, and its error lists `gzip`,
  `zstd`, and `none`.
- **R5** (`config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the start, and its error
  states the range 1 to 365.
- **R6** (`config`). A `BACKUP_RETENTION_DAYS` above 90 that passes R5 makes the job log a warning that contains the
  exact text `backup retention above 90 days`, and the start continues.
- **R7** (`config`). An `S3_ENDPOINT` with the scheme `http://` and a host that is not in cluster-hosts stops the
  start.

#### Cluster hosts

- **R8** (`config`). When every check has passed, the job logs `configuration ok` before it connects.
- **R9** (`config`). A host is listed in cluster-hosts only where `<criterion for a host inside the cluster>`.

### Justification

A bad setting is reported at the start, and no connection has been opened by then (R1).

The warning text is fixed because the alert rule `BackupRetentionLong` matches it (R6). The warning exists because
storage costs climb with the retention period (R6).

A plain `http://` endpoint outside the cluster sends credentials in clear text, and the upload still succeeds. A
warning would go unnoticed, so the start stops (R7).

### Alternatives considered

- **A1. Log a warning for a plain `http://` endpoint outside cluster-hosts and keep going.** Rejected by R7: the upload
  succeeds, so nobody would notice the warning.
- **A2. Check a setting when the code first uses it.** Rejected by R1: the job would already have connected when a
  later setting turns out bad.

## Consequences

Negative:

- An installation that uploads to a plain `http://` endpoint outside cluster-hosts stops at the start after the
  upgrade (R7). The operator has to switch to `https://` or get the host listed (R9).

## Open points

- **O1.** What qualifies a host for cluster-hosts, and where is the list kept? The answers under consideration are a
  host-name suffix such as the cluster's service domain, or an explicit list of hosts. `storage-lead` decides. It
  affects R7 and R9.
- **O2.** Does any program, such as a log query or an alert, read the `configuration ok` line? If none does, `storage-lead`
  and `sre-oncall` can drop R8. It affects R8.
- **O3.** Which cron syntax makes a `BACKUP_SCHEDULE` valid? This record assumes the syntax that the job's scheduler
  accepts. `storage-lead` decides. It affects R3.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-backup-job-checks-configuration-before-connecting.md`. The repository has no records, so I used the default directory, numbering, and the whole template. The status is `Proposed` because three open points are unresolved.

**Open points that block acceptance**
- **O1:** The notes say "a host outside the cluster" but give no test for it. What counts as a cluster host, and where is the list kept? The record has visible placeholders in the `cluster-hosts` term and in R9.
- **O2:** Does anything read `configuration ok`? I kept the line as R8 until someone answers. If nothing reads it, drop R8.
- **O3:** I assumed "valid cron expression" means whatever syntax the job's scheduler accepts. Please confirm.

**What I left out of the rules**
- **Error wording:** The `invalid value for COMPRESSION: '<value>'` text, the quoting, the `\t` and `\n` escaping, and the remedy line are not rules. Only people read them, so the contract is that each error names the setting, and for `COMPRESSION` and `BACKUP_RETENTION_DAYS` it also gives the accepted values or range (R2, R4, R5). If you want the wording fixed, I'll add it.
- **Run id and UTC timestamps:** `AGENTS.md` already states them, and a test in `internal/log` checks them. A record about configuration checks shouldn't repeat them.
- **Warning for an `S3_ENDPOINT` that ends with a slash:** I left out the warning `sre-oncall` asked for. The S3 client strips the slash, and nobody has set one, so the rule would cost code, a test, and a check on every change for a case that does no harm.
- **Warning for an empty `S3_REGION`:** I left this one out too. The S3 client already stops the start with `region must not be empty`, which is a guarantee of that dependency, and nobody has set it empty. If `sre-oncall` still wants either warning once this cost is named, it becomes a decision and I'll add the rule.

**Assumptions to check**
- I listed `storage-lead` as owner and `sre-oncall` as approver of R6, the alert text. I used the handles from the notes. Please confirm the GitHub accounts and roles.
- The repository has no reading guide, so the layer tag `config` (for `internal/config`) is my choice. I didn't add a guide. A guide commits every change under the mapped paths to `Implements` and `Defers` trailers. Do you want one?
- **Confirmation** is left out because I don't know of any test that checks these rules. It gets entries as tests land.
- The Date heading is left out until the record is accepted.
