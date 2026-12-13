### File: docs/adr/0001-refuse-uploads-over-the-size-limit.md

````markdown
# Refuse uploads larger than the limit that `UPLOAD_MAX_MB` sets

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Platform team, `<platform team account>`: approves the decision and R1 to R4.

## Context

`POST /files` in `internal/upload` stores each file that a user uploads over HTTP in the object store. The service has
no recorded limit on the size of an upload. `loadSettings` in `internal/config` reads each integer setting with
`strconv.ParseInt(value, 10, 32)` and stores it in an `int32`, so an integer setting holds at most 2147483647.

## Decision

We will refuse an upload larger than a limit that `UPLOAD_MAX_MB` sets in megabytes, with HTTP 413 and before the
service stores any of its body, and we will stop the service at start when `UPLOAD_MAX_MB` has an invalid value.

### Terms

- **upload**: a `POST /files` request.
- **limit**: the value of `UPLOAD_MAX_MB`, or its default under R3, multiplied by `<bytes per megabyte>`. O1 asks for
  the factor.
- **stores**: writes to the object store.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets a rule that requires it by
  returning an error.

### Rules

#### Size limit on uploads

- **R1** (`upload`). For every value of `UPLOAD_MAX_MB` that R4 accepts, the service refuses an upload whose body is
  larger than the limit in bytes with HTTP 413, and stores no part of that body. An upload whose body is not larger than
  the limit is not refused under this rule.
- **R2** (`upload`). When the service refuses an upload under R1, it logs the refusal at `info` level.

#### The `UPLOAD_MAX_MB` setting

- **R3** (`config`). `loadSettings` reads the limit in megabytes from the environment variable `UPLOAD_MAX_MB`, and the
  value is 25 where `UPLOAD_MAX_MB` is not set.
- **R4** (`config`). When `UPLOAD_MAX_MB` is set to a value that is not a base-10 integer, or to an integer greater than
  2147483647, the service stops the start.

### Implementation notes

Adds no requirement. Compute the limit in bytes with a 64-bit integer, because the largest value R4 accepts, multiplied
by the number of bytes per megabyte, does not fit in an `int32`. Two tests cover the rules in CI: one uploads a body one
byte over the limit and expects 413, and one starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop.

### Justification

Refusing before storing keeps an oversized body out of the object store (R1). A setting in megabytes with a default of
25 lets an operator change the limit without a code change (R3). A value that the service cannot read as a limit stops
the start, so the service never runs with a limit that nobody chose (R4).

### Alternatives considered

- **A1. Store the upload, then delete it when it is larger than the limit.** Rejected by R1: the object store would
  hold part or all of the oversized body.

## Consequences

Negative:

- An upload larger than 25 MB is refused with 413 unless an operator sets `UPLOAD_MAX_MB` to a larger value (R1, R3).
- A deployment that sets `UPLOAD_MAX_MB` to a non-integer or to a value above 2147483647 no longer starts (R4).

Follow-ups:

- Add the two tests from **Implementation notes** to CI, and list them under **Confirmation** for R1 and R4 when they
  land.

## Open points

- **O1.** How many bytes make one megabyte: 1000000 or 1048576? The platform team decides. It affects the limit (all
  rules) and the size of the body that the test for R1 sends.
- **O2.** What happens when `UPLOAD_MAX_MB` is `0`, negative, or set to an empty string? The answers under
  consideration are that the service stops the start, or that the service refuses every upload, or, for an empty string,
  that it uses the default. `@media-lead` decides. It affects R3 and R4.
- **O3.** Is the ceiling of 2147483647 a choice, or only the range of the `int32` that `loadSettings` uses? R4 is
  written as if the ceiling is a choice. If it is not, the platform team decides the ceiling, and R4 changes.
- **O4.** How does the service refuse an upload with no `Content-Length` before it stores any part of the body? The
  answers under consideration are to buffer up to the limit before the first write, or to refuse such an upload. The
  platform team decides. It affects R1.
````

### Message to the user

I wrote one record, `docs/adr/0001-refuse-uploads-over-the-size-limit.md`, with status `Proposed`. It has open points, and the platform team's account is still missing.

**Questions**
1. What is the platform team's GitHub account? I left `<platform team account>` in **Participants and approvers**.
2. Do you want a reading guide in a `README.md` under `docs/adr/`, plus a paragraph in `AGENTS.md`? A guide commits the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers. I did not add one. Because there is no guide, the rules carry layer tags by component (`upload`, `config`).
3. Open points O1 to O4 need answers before the status can become `Accepted`:
   - O1: does a megabyte mean 1000000 or 1048576 bytes? The "one byte over" test depends on this.
   - O2: what happens for `0`, a negative value, or an empty `UPLOAD_MAX_MB`?
   - O3: is the 2147483647 ceiling a choice, or just the `int32` that `loadSettings` happens to use?
   - O4: how does the service refuse a body with no `Content-Length` before it stores any of it?
4. Was a size limit already in force before this? If it was, I need to know how, so the record can say what an existing installation gets on upgrade.

**Proposed split.** The notes hold three decisions, and I recorded only the first.
- **Config validation:** `loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level before it exits. A different reason changes it, so it should be its own record.
- **MinIO integration tests:** moving the tests from the in-memory fake to a MinIO container is a separate decision about how the service is tested.
- Do you want me to write either of these?

**Left out of the rules**
- The wording `file too large: got <n> MB, limit <m> MB`. No program reads it, so R2 fixes only the `info` level. Tell me if the wording is meant to be fixed.
- The two CI tests have no entry under **Confirmation** yet, because they don't exist. They appear under Follow-ups and should be added to Confirmation when they land.
