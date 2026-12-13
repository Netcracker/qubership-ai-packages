### File: docs/adr/0001-check-backup-configuration-before-connecting.md

````markdown
# Check the backup job's settings before it connects, and stop the start on a bad one

## Status

Proposed

### Owner

`storage-lead`

### Participants and approvers

- Owner of the job, `storage-lead`: decides and approves R1 to R7.
- SRE on call, `sre-oncall`: approves R6, because the Alertmanager rule `BackupRetentionLong` depends on it.

## Context

`example/pg-backup` is a Go job. Every night it dumps a PostgreSQL database and uploads the dump to an S3-compatible
bucket. `internal/config` reads and checks its settings.

Storage costs climb with `BACKUP_RETENTION_DAYS`. The Alertmanager rule `BackupRetentionLong` matches the exact text
`backup retention above 90 days` in the start warning.

An `S3_ENDPOINT` with plain `http://` sends the credentials over the network in clear text. The upload still succeeds,
so nothing shows that the credentials were exposed.

The meeting of 2026-12-10 (`storage-lead`, `sre-oncall`) settled the decision below.

## Decision

We will check the settings of the backup job before it connects to any service, and stop the start where a setting is
invalid, with an error that names the setting.

### Terms

- **stops the start**: the process exits with code 2 before it connects to any service. `internal/config` meets it by
  returning an error that the entry point turns into that exit.
- **in-cluster host**: `<test for a host inside the cluster>`. O1 asks for it.

### Rules

#### When the checks run

- **R1** (`internal/config`). The job checks `BACKUP_SCHEDULE`, `COMPRESSION`, `BACKUP_RETENTION_DAYS`, and
  `S3_ENDPOINT` before it connects to any service.
- **R2** (`internal/config`). When every setting checked by R1 passes, the job logs `configuration ok` before it
  connects to any service.

#### Settings that stop the start

- **R3** (`internal/config`). A `BACKUP_SCHEDULE` that is not a valid cron expression stops the start, and the error
  names `BACKUP_SCHEDULE`.
- **R4** (`internal/config`). A `COMPRESSION` other than `gzip`, `zstd`, or `none` stops the start, and the error names
  `COMPRESSION` and lists `gzip`, `zstd`, and `none`.
- **R5** (`internal/config`). A `BACKUP_RETENTION_DAYS` that is not a whole number from 1 to 365 stops the start, and
  the error names `BACKUP_RETENTION_DAYS` and the range 1 to 365.
- **R7** (`internal/config`). An `S3_ENDPOINT` whose scheme is `http` and whose host is not an in-cluster host stops
  the start, and the error names `S3_ENDPOINT`.

#### Warning on long retention

- **R6** (`internal/config`). A valid `BACKUP_RETENTION_DAYS` above 90 does not stop the start. The job logs a warning
  at start whose message contains `backup retention above 90 days`, unchanged.

### Justification

Each error names the setting so that the operator knows which variable to fix (R3, R4, R5, R7). The job checks before it
connects so that a bad setting never costs a connection (R1).

The `http` endpoint stops the start because the upload would succeed over it and the exposed credentials would go
unnoticed (R7). The warning text stays as it is because `BackupRetentionLong` matches it (R6).

### Alternatives considered

- **A1. Log a warning for an `http` endpoint outside the cluster and continue.** Rejected by R7: the upload succeeds,
  so nobody would notice the warning or the exposed credentials.

## Consequences

Negative:

- An installation whose `S3_ENDPOINT` uses plain `http://` to a host that is not an in-cluster host stops the start
  after this change (R7).
- An installation whose `COMPRESSION`, `BACKUP_SCHEDULE`, or `BACKUP_RETENTION_DAYS` fails its check stops the start
  after this change (R3, R4, R5).

## Open points

- **O1.** What makes a host an in-cluster host: a list of names, a suffix such as `.svc`, or another test? If the set
  is expected to change, it should be a named set kept in one file. `storage-lead` decides. Affects R7.
- **O2.** Does anything read the `configuration ok` line, such as a dashboard or an alert? `sre-oncall` checks. If
  something does, R2 stays as written. If nothing does, R2 can go, because the text of a log line that nothing reads
  belongs in the code. `storage-lead` decides. Affects R2.
- **O3.** The notes do not say whether the error of R7 names `S3_ENDPOINT`. The rule assumes it does, as the other
  errors name their setting. `storage-lead` confirms. Affects R7.
````

### Message to the user

I wrote the record as `Proposed`, with `storage-lead` as owner. Three open points block `Accepted`: O1 asks what counts as a host inside the cluster, O2 asks whether anything reads `configuration ok`, and O3 asks whether the `S3_ENDPOINT` error names the setting. I did not invent a test for "outside the cluster". R7 carries a visible placeholder until `storage-lead` answers.

I left out these notes on purpose:

- **Wording of the `COMPRESSION` error.** The quoting, the `\t` and `\n` escaping, and the remedy line stay in the code, because only people read them. R4 keeps what a reader needs: the setting and the three values.
- **Run id and UTC timestamps.** `AGENTS.md` already states them for `internal/log`, and a test checks them. A rule here would duplicate that. The job needs no departure from it.
- **Warning for an `S3_ENDPOINT` trailing slash.** The S3 client strips the slash and nobody has set one, so a warning would cost code and tests for no gain.
- **Warning for an empty `S3_REGION`.** The S3 client already stops the start with `region must not be empty`, and nobody has set it empty. If `sre-oncall` still wants either warning once its cost is clear, say so and I will add it as a rule.

Other points:

- The repository has no reading guide and no `docs/adr/` directory. I used `docs/adr/` and number 0001, and the layer tag is the package `internal/config`. Do you want a guide in `docs/adr/README.md`? It would commit the team to ending every commit message and pull request description with `Implements:` and `Defers:` trailers, and it would add a paragraph to `AGENTS.md`.
- No test is named under **Confirmation** because I know of none. Add entries when the tests land.
- The date is left out until the record is accepted.
