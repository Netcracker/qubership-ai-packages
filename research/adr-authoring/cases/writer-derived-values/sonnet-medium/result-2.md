### File: docs/adr/0001-limit-upload-size.md

````markdown
# Refuse an upload larger than the limit set by `UPLOAD_MAX_MB` with HTTP 413

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R5.

## Context

The service stores files that users upload over HTTP. `internal/upload` handles `POST /files`. `internal/config` reads
the settings from environment variables in `loadSettings`, which parses each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`.

## Decision

We will refuse with HTTP 413 any upload larger than a limit that the environment variable `UPLOAD_MAX_MB` sets in
megabytes, and the limit is 25 megabytes where the variable is unset.

### Terms

- **upload**: a `POST /files` request.
- **MB**: `<bytes per MB>` bytes (O1).
- **upload limit**: the size in MB that R3 gives.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets it by returning an error.

### Rules

#### The limit

- **R1** (`upload`). The service refuses an upload whose file is larger than the upload limit with HTTP 413, before it
  stores any of the body.
- **R2** (`upload`). The service logs each upload that R1 refuses at `info` level as
  `file too large: got <n> MB, limit <m> MB` (O2).

#### The setting

- **R3** (`config`). The service reads the upload limit, in MB, from the environment variable `UPLOAD_MAX_MB`, and the
  limit is 25 MB where `UPLOAD_MAX_MB` is unset.
- **R4** (`config`). A value of `UPLOAD_MAX_MB` that is not a whole number, or that the type of the setting cannot hold,
  stops the start (O3).

### Implementation notes

Adds no requirement. Add two tests to CI: one uploads a file that is one byte over the upload limit and expects 413,
and one starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop. List them under **Confirmation** for R1
and R4 once they exist.

### Justification

Refusing an upload before its body is stored (R1) means that a refused file leaves nothing in the object store. A limit
read from an environment variable (R3) lets an installation change it without a rebuild. A value that cannot be used
stops the start (R4), so a misconfigured installation fails at deploy time and not on the first large upload.

### Alternatives considered

- **A1. Store the upload, then delete it where it is over the limit.** Rejected by R1: the oversized body reaches the
  object store before the refusal.
- **A2. Compile the limit into the service.** Rejected by R3: an installation could not change it without a rebuild.

## Consequences

Negative:

- An installation that does not set `UPLOAD_MAX_MB` refuses every upload over 25 MB (R1, R3).

## Open points

- **O1.** How many bytes is one MB: 1000000 or 1048576? The owner, `@media-lead`, decides. It affects R1, R3, and the
  size at which the test for R1 sits one byte over the limit.
- **O2.** Does an alert or a log query match the text of the R2 message? If one does, the text stays in R2. If none
  does, R2 will say only that the log record names the file size and the limit, and the wording moves to the code.
  The owner decides.
- **O3.** What happens to a value of `UPLOAD_MAX_MB` that is zero or negative? It parses, so R4 does not stop the
  start, and every upload would then be refused. Answers: accept it as is, or stop the start. The owner decides. It
  affects R3 and R4.
````

### Message to the user

I wrote one record, `docs/adr/0001-limit-upload-size.md`, with the status `Proposed`. It has open points, and the platform team has not signed off yet. I also made some judgment calls on the notes.

**Split into separate records.** I left out two items because they are different decisions with their own reasons to change:

1. **Start-time settings validation.** `loadSettings` would collect every invalid setting into one error, and `main` would log it at `error` level before it exits. This concerns all settings, not only the upload limit. I suggest a record titled "Report every invalid setting in one start error". R4 here would then rely on it. Should I write it?
2. **Integration tests against MinIO.** Moving the tests from the in-memory fake to a MinIO container is a decision about how the system is tested. It needs its own record.

**Tests as requirements.** The two CI tests are not rules, because a test of a rule is not a requirement of its own. I described them in **Implementation notes**. They go into **Confirmation** for R1 and R4 once they exist.

**Left out as a retelling of the code.** The maximum of 2147483647 follows from the `int32` type. R4 states the decision behind it: a value the setting's type cannot hold stops the start.

**Questions for you:**

- What is the platform team's account? I left `<platform team account>` in **Participants and approvers**.
- Do you want a reading guide? A `README.md` beside the records would map layers to paths and commit to the `Implements` and `Defers` trailers on every change to the code it maps. Without one, the layer tags `upload` and `config` in the rules are my own names for `internal/upload` and `internal/config`, and no change owes the trailers. Should I add the guide?
- Open points O1 to O3 block `Accepted`. O1 asks how many bytes one MB is, O2 whether anything matches the log text, and O3 what a zero or negative limit does.
- The notes give no reasons or rejected options. The **Justification** and the two alternatives are inferred from the rules, so please check them.
- I assumed that no upload limit existed before. If one did, the **Negative** consequence about the new default needs rewording.
