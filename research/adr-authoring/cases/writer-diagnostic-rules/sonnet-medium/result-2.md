### File: docs/adr/0001-check-backup-job-configuration-before-connecting.md

````markdown
# Check the backup job's configuration before it connects to anything, and stop the start on a bad setting

## Status

Proposed

## Context

The backup job dumps a PostgreSQL database every night and uploads the dump to an S3-compatible bucket. It reads its
settings from `internal/config`. The storage lead owns the job and decided this at the meeting of 2026-12-10, together
with the on-call SRE.

A misconfiguration found late wastes a nightly run. Some misconfigurations are not found at all. With a plain `http://`
`S3_ENDPOINT`, the upload still succeeds and sends the credentials over the network in clear text, so nobody notices.

The Alertmanager rule `BackupRetentionLong` fires on the exact text `backup retention above 90 days`.

The S3 client strips a trailing slash from `S3_ENDPOINT` and stops the start with `region must not be empty` when
`S3_REGION` is empty.

## Decision

We will check the settings of the backup job before it opens any connection, and a setting that fails its check stops
the start.

### Terms

- **setting**: an environment variable that `internal/config` reads.
- **connection**: a network connection that the job opens, to PostgreSQL or to S3.
- **stops the start**: the process exits with code 2 before it opens a connection. `internal/config` meets this by
  returning an error that the entry point turns into the exit.
- **cluster host**: `<cluster host test>`. O1 asks for it.

### Rules

#### Order of the checks

- **R1** (`config`). The job checks `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and `S3_ENDPOINT` before
  it opens a connection.

#### Values of the settings

- **R2** (`config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error names
  `BACKUP_SCHEDULE`.
- **R3** (`config`). A `COMPRESSION` value other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R4** (`config`). A `BACKUP_RETENTION_DAYS` value that is not a whole number from 1 to 365 stops the start, and the
  error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R5** (`config`). A `BACKUP_RETENTION_DAYS` value above 90 and within the range of R4 makes the job log a warning
  at start whose message is `backup retention above 90 days`. The start continues.
- **R6** (`config`). An `S3_ENDPOINT` with the scheme `http` and a host that is not a cluster host stops the start,
  and the error names `S3_ENDPOINT`.

#### Result of the checks

- **R7** (`config`). When every check of R2, R3, R4, and R6 passes, the job logs `configuration ok` before it opens a
  connection.

### Implementation notes

Adds no requirement. Run the checks in one function of `internal/config` that returns an error for the first failed
setting. The entry point maps that error to the exit. A table-driven test in `internal/config` can cover each rule, one
row per case.

### Justification

Checking before any connection (R1) means a bad setting costs no connection and no partial run. The error for each
setting names that setting, so the operator knows which variable to fix (R2, R3, R4). For `COMPRESSION` and
`BACKUP_RETENTION_DAYS`, the error also gives the accepted values or range. The warning keeps its exact text because
the Alertmanager rule `BackupRetentionLong` matches it (R5). Plain `http` to a host outside the cluster is refused and
not only warned about, because the upload succeeds and the clear-text credentials would go unnoticed (R6).

## Consequences

Negative:

- An installation whose `S3_ENDPOINT` is plain `http` to a host that is not a cluster host stops the start after the
  upgrade (R6). Such an installation has to move to `https` or to a cluster host. In return, the credentials no longer
  cross the network in clear text.
- The text `backup retention above 90 days` is fixed by the Alertmanager rule (R5). Changing it needs a change to
  `BackupRetentionLong` too.

## Open points

- **O1.** Which hosts count as cluster hosts for R6? The storage lead decides. The answers under consideration are a
  fixed suffix test, such as a Kubernetes service domain, or a named set of hosts kept in one file of the repository.
  Affects R6 and the term **cluster host**.
- **O2.** Which cron syntax is valid for R2: five fields only, five or six fields, or also descriptors such as
  `@daily`? The storage lead decides. Affects R2.
- **O3.** Does anything read the line `configuration ok`, such as a log-based alert or a health check? Nobody at the
  meeting knew. If nothing reads it, R7 can drop the exact text and require only a record that the checks passed. The
  storage lead and the on-call SRE decide. Affects R7.
- **O4.** The notes do not say that the error of R6 names `S3_ENDPOINT`. The rule assumes it does, as the errors of R2,
  R3, and R4 name their settings. The storage lead confirms. Affects R6.
````

### Message to the user

I wrote the ADR as `Proposed`. It has four open points, so it can't be `Accepted` yet:

- **O1:** which hosts count as "outside the cluster" for the plain `http://` refusal. I left a visible placeholder in the **cluster host** term instead of guessing.
- **O2:** which cron syntax counts as valid.
- **O3:** whether anything reads `configuration ok`. Until someone answers, R7 keeps the exact text.
- **O4:** whether the `S3_ENDPOINT` error should name the setting. I assumed it should, as the other errors do.

I left some of the notes out of the rules:

- **COMPRESSION error format:** the single-quoted value, the `\t` and `\n` escaping, and the "set COMPRESSION to one of gzip, zstd, none" remedy line are not rules. Only people read these lines, so the rule requires only that the error names the setting and lists the three values. If you want the wording fixed too, tell me and I'll add it as a rule.
- **Run id and UTC timestamps:** `AGENTS.md` already requires them, and `internal/log` has a test for them. Restating them here would give them two homes.
- **Warnings for a trailing slash in `S3_ENDPOINT` and an empty `S3_REGION`:** I left both out. The S3 client already handles each case, and nobody has ever set either one. A rule would cost code, a test, and a check on every change for a case that is harmless or already stopped.

Questions for you:

1. Does the job check any settings beyond `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and `S3_ENDPOINT`? The notes say "every setting", but they only describe these four. R1 names only these four.
2. Who should be the owner and approvers? The repository has no other records, so I didn't add those fields.
3. Do you want a reading guide, with `Implements:` and `Defers:` trailers on commits and pull request descriptions? I didn't add one, because it commits the team to that process.
