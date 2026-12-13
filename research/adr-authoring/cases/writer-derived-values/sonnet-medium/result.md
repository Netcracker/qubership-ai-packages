### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse an upload larger than a limit that `UPLOAD_MAX_MB` sets

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: owns this record.
- Platform team: approves R1 to R4.

## Context

`media-store` is a Go service that stores files that users upload with `POST /files`. `internal/upload` handles that
endpoint. `internal/config` reads the settings from environment variables in `loadSettings`, which parses each integer
setting with `strconv.ParseInt(value, 10, 32)` and stores it in an `int32`.

## Decision

We will refuse an upload larger than a limit that the operator sets in megabytes with `UPLOAD_MAX_MB`, and we will
default that limit to 25 MB.

### Terms

- **upload**: one `POST /files` request.
- **upload size**: the number of bytes in the body of an upload. O2 asks whether the file part alone is meant.
- **upload limit**: the value of `UPLOAD_MAX_MB`, or the default of R2, in megabytes. One megabyte is `<bytes per MB>`
  bytes; O1 asks for the number.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets it by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). The service answers an upload whose upload size is greater than the upload limit with HTTP 413 and
  stores no part of its body in the object store. An upload whose upload size equals the upload limit is not refused
  for its size.
- **R4** (`upload`). When the service refuses an upload under R1, it writes one log record at `info` level that gives
  the upload size and the upload limit in megabytes, with the text `file too large: got <n> MB, limit <m> MB`. O3 asks
  whether this text is matched by a program.

#### The setting

- **R2** (`config`). Where `UPLOAD_MAX_MB` is unset, the upload limit is 25 MB.
- **R3** (`config`). A value of `UPLOAD_MAX_MB` that is not a decimal whole number, or that the integer type of the
  setting cannot hold, stops the start. O4 asks about zero and negative values.

### Implementation notes

Adds no requirement. Add an integration test that uploads a file one byte over the upload limit and expects 413, and a
test that starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop. Run them in CI.

### Justification

An operator can size the limit to the deployment, and the default gives every installation a bound without any setting
(R2). A refusal before the body is stored keeps an oversized file out of the object store (R1). A bad value that stops
the start is found when the service is deployed, not when the first user uploads (R3).

### Alternatives considered

- **A1. Use the default limit when `UPLOAD_MAX_MB` is not a number.** Rejected by R3: the operator would believe a limit
  is in force that the service does not apply.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses uploads above 25 MB (R2). O5 asks whether any earlier
  behavior changes for existing installations.

## Open points

- **O1.** How many bytes make one megabyte, 1000000 or 1048576? `@media-lead` decides. It affects R1 and the test that
  uploads one byte over the limit.
- **O2.** Is the upload size the whole request body, or only the bytes of the file part of a multipart body?
  `@media-lead` decides. It affects R1. This record assumes the whole request body.
- **O3.** Does an alert or a log query match the text `file too large: got <n> MB, limit <m> MB`? If so, R4 keeps the
  text. If not, R4 is reduced to what the record must let a reader find: the upload size and the upload limit.
  `@media-lead` decides.
- **O4.** Does the service accept `0` and negative values of `UPLOAD_MAX_MB`, given that the current parsing accepts
  them? The answers are: accept them, or stop the start on them. `@media-lead` decides. It affects R3.
- **O5.** Did the service apply an upload limit before this record, and what was it? If the default of R2 lowers or
  adds a limit, a rule must say what an existing installation gets on upgrade. `@media-lead` decides. It affects R2.
````

### Message to the user

I wrote one record, ADR-0001, which is `Proposed`. It covers the upload limit only: the 413 refusal, the default of 25, the `UPLOAD_MAX_MB` setting, and the log line on refusal. Your notes hold two more decisions. Each has a different reason to change, so each should be its own record. I haven't written them. Should I draft both?

1. **Startup configuration errors.** `loadSettings` would collect every invalid setting into one error, and `main` would log it at `error` level before it exits. This applies to all settings, not just the upload limit.
2. **Integration tests against MinIO.** The tests would move from the in-memory fake to a MinIO container. How the system is tested is a decision.

What I left out of the rules:
- **Largest `UPLOAD_MAX_MB` value (2147483647):** it only restates what `int32` holds. R3 states the decision instead: a value the setting's type cannot hold stops the start.
- **CI tests:** they are not rules. They are in Implementation notes for now. Once they exist, they should be added to a Confirmation section as the checks for R1 and R3.

Questions, also recorded as open points. The record can't become `Accepted` until they are answered.
- **O1:** is a megabyte 1000000 or 1048576 bytes? The "one byte over" test depends on it. The Terms section has a visible `<bytes per MB>` placeholder.
- **O2:** is the upload size the whole request body, or only the file part?
- **O3:** does any alert or log query match `file too large: got <n> MB, limit <m> MB`? If not, R4 can drop the exact text.
- **O4:** are `0` and negative values valid? `ParseInt` accepts them today.
- **O5:** did the service have a limit before this? If the default of 25 changes behavior for existing installations, a rule must say what an upgrade gets.

Other things to check:
- **Justification and Alternatives:** your notes give no reasons, so the Justification and the one alternative (A1) are my inference. Please correct them.
- **Approver:** I named "Platform team" without an account. Tell me the GitHub handle if there is one.
- **Date:** the Date heading is left out until the record is accepted.
- **Reading guide:** the repository has no guide, so I didn't add one. A guide would commit the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers. It would also need a short paragraph in the agent instructions. Do you want it? The layer tags `upload` and `config` follow the package names, because no guide defines layers.
- **Cross-record rules:** the "all settings collect their errors" decision belongs in a separate record. R3 doesn't say how the start error reads.
