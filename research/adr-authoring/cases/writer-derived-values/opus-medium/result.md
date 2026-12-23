### File: docs/adr/0001-upload-size-limit.md

````markdown
# Refuse uploads larger than the limit in `UPLOAD_MAX_MB` with HTTP 413

## Status

Proposed

## Context

`internal/upload` handles `POST /files`, which takes the files that users upload over HTTP and writes them to an object
store. `internal/config` reads the service's settings from environment variables in `loadSettings`. That function parses
each integer setting with `strconv.ParseInt(value, 10, 32)` and stores it in an `int32`.

The service needs a limit on the size of an upload that operators can set for each installation.

## Decision

We will refuse any upload larger than a limit that operators set in megabytes through `UPLOAD_MAX_MB`. The service
responds with HTTP 413 and stores none of the refused body.

### Terms

- **upload**: a `POST /files` request.
- **upload size**: the number of bytes in the request body of an upload.
- **MB**: 1048576 bytes.
- **upload limit**: the size that R3 sets.
- **unset**: absent from the process environment. A variable set to the empty string is not unset.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets this by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). When the upload size of an upload is larger than the upload limit, the service responds with
  status 413, and the object store holds no object from that upload's body.
- **R2** (`upload`). When the service refuses an upload under R1, it writes a log record at `info` level with the text
  `file too large: got <n> MB, limit <m> MB`. In that text, `<n>` is the upload size and `<m>` is the upload limit,
  both in MB.

#### The setting

- **R3** (`config`). The upload limit is the value of the environment variable `UPLOAD_MAX_MB`, in MB. Where
  `UPLOAD_MAX_MB` is unset, the upload limit is 25 MB.
- **R4** (`config`). When the value of `UPLOAD_MAX_MB` is not a base-10 integer, or is outside the range that
  `internal/config` accepts for an integer setting, the service stops the start, and the error names `UPLOAD_MAX_MB`.

### Implementation notes

Adds no requirement. Refuse an upload with a `Content-Length` larger than the upload limit before you read its body.
For a body without `Content-Length`, wrap it in `http.MaxBytesReader` with the upload limit in bytes, and map
`*http.MaxBytesError` to 413. If the handler streams the body to the object store while it reads, abort the store
write when the limit is hit, so that no object remains. Compute the limit in bytes as an `int64`, such as
`int64(maxMB) << 20`, because the largest value of `UPLOAD_MAX_MB` overflows an `int32` once you convert it to bytes. Use
`os.LookupEnv` to tell an unset `UPLOAD_MAX_MB` from an empty one.

The meeting asked for two tests in CI. One uploads a file one byte larger than the upload limit and expects 413 (R1).
The other starts the service with `UPLOAD_MAX_MB=abc` and expects it to stop (R4).

### Justification

The meeting notes record the choices but not the reasons for them. The reasons below are inferred from the choices,
and the approvers should confirm them.

R1 refuses an oversized upload before its body becomes an object. A refused upload therefore takes no storage and
leaves nothing to clean up. The `info` level in R2 fits an event that the service handles as designed: the client sent
too much, and the service did not fail. R4 shows a mistyped `UPLOAD_MAX_MB` to the operator at deploy time. Without it,
the service would keep running with a limit that nobody chose.

### Alternatives considered

- **A1. Store the body, compare its size with the limit, and delete the object if it is too large.** Rejected by R1:
  the object stays in the store until the delete runs, and it stays there for good if the delete fails.
- **A2. Fall back to 25 MB when `UPLOAD_MAX_MB` is invalid, and log a warning.** Rejected by R4: the service would run
  with a limit that the operator did not set, and a warning at start is easy to miss.

## Consequences

Negative:

- An installation that leaves `UPLOAD_MAX_MB` unset has a limit of 25 MB after the upgrade (R3). From then on, an
  upload larger than 25 MB gets 413, whatever the service did with it before.
- Operators can set the limit only in whole megabytes, so a limit such as 1.5 MB is not possible (R3, R4). In return,
  the setting is one integer, and its unit matches the default that the meeting chose.

## Open points

- **O1.** Is a megabyte 1048576 bytes or 1000000 bytes? This record assumes 1048576. The two answers differ by about
  1.2 MB at the default of 25 MB, and the test that uploads one byte over the limit depends on the answer. `@media-lead`
  decides. Affects **MB**, R1, R2, and R3.
- **O2.** Does the upload size count the whole request body, or only the bytes of the file where `POST /files` takes a
  multipart body? This record assumes the whole body. With that answer, a file exactly at the limit is refused once
  multipart headers wrap it. `@media-lead` decides. Affects **upload size** and R1.
- **O3.** Should a value of `UPLOAD_MAX_MB` below 1 stop the start? Under R4 as written, the service accepts it, so `0`
  refuses every non-empty upload and a negative value refuses every upload. The answers under consideration are
  "accept it" (as written) and "stop the start". `@media-lead` decides. Affects R4.
- **O4.** Does any program match the text of the log record in R2, such as an alert or a saved log query? If one does,
  the text is an interface and stays in R2. If none does, R2 keeps the `info` level and requires only that the record
  names the upload size and the upload limit. `@media-lead` decides. Affects R2.
- **O5.** In the log record of R2, how is `<n>` rounded, and what does it hold when the request has no
  `Content-Length` and the service stops reading at the limit? With rounding down, an upload one byte over 25 MB logs
  `got 25 MB, limit 25 MB`. The answers under consideration are rounding up, or giving `<n>` in bytes; and, for a body
  without `Content-Length`, the bytes read before the refusal, or no size at all. `@media-lead` decides. Affects R2.
````

### Message to the user

I wrote the record as `docs/adr/0001-upload-size-limit.md`, with the status `Proposed`. The notes say the platform team approved it, but the record can't be `Accepted` until O1–O5 are answered: the size of a megabyte, what counts toward the upload size, values below 1, whether a program matches the log text, and how `<n>` is rounded in that text. Once they're settled, the status becomes `Accepted` and a Date heading is added.

**Two parts of the notes need records of their own.** They have different owners or different reasons to change, so I didn't put them in this one. Should I write them?

- `loadSettings` collects every invalid setting into one error, and `main` logs that error at `error` level before it exits. This covers every setting, not only the upload limit. R4 of this record only requires that an invalid `UPLOAD_MAX_MB` stops the service at startup and that the error names the variable.
- The integration tests move from the in-memory fake to a MinIO container. This is a decision about how the service is tested.

**What I left out or moved:**

- **The two CI tests:** I didn't make them rules. A requirement that only asks for a test of another rule isn't a rule of its own. They're described in Implementation notes, and once they're in CI they should be added under Confirmation for R1 and R4.
- **The limit of 2147483647:** this comes from the `int32` that `loadSettings` parses into, not from a decision. So R4 refers to "the range that `internal/config` accepts for an integer setting" instead of copying the number. I suggest adding the range of integer settings to a page of limits, such as `docs/limits.md`.
- **The log text:** under this skill, exact wording usually stays out of the rules. I kept `file too large: got <n> MB, limit <m> MB` in R2 for now, because I can't tell whether an alert or log query matches it. O4 asks.
- **Owner and approvers:** the repository has no convention for these fields, so I left out `@media-lead` and the platform team's approval. Should the record carry Owner and Participants headings?

**Other questions:**

- Does the service have an upload limit today? The Negative consequence assumes an installation without `UPLOAD_MAX_MB` might have accepted uploads over 25 MB before. If a lower limit already applies, I'll reword it.
- Should I add a reading guide in `docs/adr/README.md`? It would map layers such as `upload` → `internal/upload` and `config` → `internal/config`. It would also commit the team to ending the commit message and pull request description of every change to that code with `Implements:` and `Defers:` lines that name the rules.
