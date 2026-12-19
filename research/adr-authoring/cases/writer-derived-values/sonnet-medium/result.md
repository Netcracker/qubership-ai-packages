### File: docs/adr/0001-refuse-uploads-over-the-size-limit.md

````markdown
# Refuse an upload larger than the limit in `UPLOAD_MAX_MB` with HTTP 413

## Status

Proposed

## Context

The service stores files that users upload with `POST /files`. `internal/config` reads its settings from environment
variables in `loadSettings`. For each integer setting, `loadSettings` calls `strconv.ParseInt(value, 10, 32)` and
stores the result in an `int32`.

## Decision

We will refuse an upload larger than the limit with HTTP 413 before the service stores it. The limit is set in
megabytes by `UPLOAD_MAX_MB` and is 25 MB by default. An invalid `UPLOAD_MAX_MB` stops the start.

### Terms

- **MB**: `<bytes per MB>` bytes (O1).
- **upload size**: the number of bytes in the file content that `POST /files` receives (O2).
- **limit**: the value of `UPLOAD_MAX_MB` in MB, as R2 and R3 set it.
- **stops the start**: the process exits before it serves a request. A function that reads the settings meets this by
  returning an error to its caller.

### Rules

#### Refusing an upload

- **R1** (`upload`). `POST /files` responds with HTTP 413 and stores no part of the upload when the upload size is
  larger than the limit. An upload whose size equals the limit is not refused for its size.
- **R2** (`upload`). When `POST /files` refuses an upload under R1, the service logs one record at `info` level. The
  record gives the upload size and the limit, both in MB.

#### The setting

- **R3** (`config`). When `UPLOAD_MAX_MB` is unset, the limit is 25 MB.
- **R4** (`config`). When `UPLOAD_MAX_MB` is set to a value that is not an integer in decimal notation, or that is
  larger than the largest value the setting can hold, the service stops the start.

### Implementation notes

Adds no requirement. Add two tests to CI. The first uploads a file one byte over the limit and expects 413. The second
starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop. Write the first once O1 and O2 are settled, because
they decide how many bytes make "one byte over".

## Consequences

Negative:

- A mistyped `UPLOAD_MAX_MB` stops the whole service. It does not fall back to the default (R4).

## Open points

- **O1.** How many bytes make one MB: 1000000 or 1048576. The approvers decide. The answer sets the limit in bytes for
  R1, R2, and R3.
- **O2.** What the upload size measures: the bytes of the file content, as this draft assumes, or the bytes of the whole
  request body. The approvers decide. The answer affects R1 and R2.
- **O3.** What a value of `UPLOAD_MAX_MB` that is zero or negative does: stops the start, or is accepted as it stands.
  The approvers decide. The answer affects R4.
````

### Message to the user

I wrote one record, for the upload size limit. The notes cover three decisions. I propose a separate record for each of the other two:

- **Settings validation:** `loadSettings` collects every invalid setting and returns them in one error, and `main` logs it at `error` level. This applies to every setting, not only `UPLOAD_MAX_MB`. It has a different reason to change.
- **Integration tests on MinIO:** moving the tests from the in-memory fake to a MinIO container is a decision about how the system is tested and about a dependency.

Tell me if you want either record drafted.

What I decided, and what I left out:

- **Status:** `Proposed`. Three open points block acceptance: bytes per MB (O1), what "upload size" measures (O2), and what a zero or negative value does (O3). I assumed the upload size is the file content.
- **Log text:** I kept the level and the contents (upload size and limit, in MB) and left the wording `file too large: got <n> MB, limit <m> MB` out of the rules. Does anything match that text, such as an alert or a log query? If so, I'll put the text in R2 as a published interface.
- **`int32` bound:** R4 says "larger than the largest value the setting can hold" and does not give 2147483647. That number comes from the `int32` in `loadSettings`, not from a decision. I suggest listing it on a page of limits, for example `docs/limits.md`: `UPLOAD_MAX_MB`, at most 2147483647, set by the `int32` that `loadSettings` parses into. R4 can then cite that page.
- **Confirmation:** I left it out because the two CI tests don't exist yet. Add entries naming them once they land. The Implementation notes describe both tests.
- **Justification and Alternatives considered:** the notes give no reasons or rejected options, so I invented none. Send them if you want those sections.
- **Owner and approvers:** the repository has no records that carry these fields, so I left out `@media-lead` and the platform team's approval. Tell me if you want the fields.
- **Upgrade behavior:** does an existing installation have a limit today? If not, the default of 25 MB newly refuses larger uploads on upgrade. I'd then add a rule and a Negative entry for that.
- **Reading guide:** I did not add a `README.md` guide or an `AGENTS.md` paragraph. The guide commits the team to ending every commit message and pull request description with `Implements:` and `Defers:` trailers for code under the paths it maps. Do you want it?
