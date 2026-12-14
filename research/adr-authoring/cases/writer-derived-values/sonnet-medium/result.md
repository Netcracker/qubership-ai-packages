### File: docs/adr/0001-refuse-an-upload-larger-than-the-limit.md

````markdown
# Refuse an upload larger than `UPLOAD_MAX_MB` megabytes with HTTP 413

## Status

Proposed

### Owner

`media-lead`

### Participants and approvers

- Platform team, `<platform team account>`: approves R1 to R4.

## Context

The service stores files that users upload over HTTP to `POST /files`, which `internal/upload` handles.
`internal/config` reads the settings from environment variables in `loadSettings`. For each integer setting,
`loadSettings` calls `strconv.ParseInt(value, 10, 32)` and stores the result in an `int32`.

## Decision

We will refuse an upload larger than the limit with HTTP 413 and store none of its body. Operators set the limit in
megabytes with `UPLOAD_MAX_MB`, and it is 25 MB when they do not.

### Terms

- **limit**: the value of `UPLOAD_MAX_MB` in megabytes, converted to bytes. A megabyte is `<bytes per MB>` bytes (O1).
  A body is larger than the limit when its size in bytes is greater than the limit in bytes.
- **stops the start**: the process exits before it serves a request. `loadSettings` meets it by returning an error.

### Rules

#### Refusing an upload

- **R1** (`upload`). The handler of `POST /files` answers a request whose body is larger than the limit with HTTP 413,
  and stores no part of that body in the object store.
- **R2** (`upload`). When the handler of `POST /files` refuses an upload because its body is larger than the limit, it
  logs `file too large: got <n> MB, limit <m> MB` at `info` level, where `<n>` is the size of the upload and `<m>` is
  the limit (O3).

#### The setting

- **R3** (`config`). `loadSettings` takes the limit from `UPLOAD_MAX_MB`, and the limit is 25 MB when `UPLOAD_MAX_MB` is
  not set (O2).
- **R4** (`config`, `main`). A value of `UPLOAD_MAX_MB` that is not a whole number written in decimal, or that is larger
  than `loadSettings` accepts for an integer setting, stops the start.

### Confirmation

- **R1**: an integration test in `test/integration` uploads a file one byte larger than the limit and expects HTTP 413.
- **R4**: an integration test starts the service with `UPLOAD_MAX_MB=abc` and expects the process to exit.

### Implementation notes

Adds no requirement. Wrap the request body in a reader that stops at the limit, such as `http.MaxBytesReader`, and
discard any partial object when the reader reports that the limit was exceeded.

### Justification

An upload that is already refused takes no space in the object store (R1). Operators can change the limit without a
new build, and the default applies where they do not (R3). A bad value stops the start, so the service never runs with
a limit nobody chose (R4).

### Alternatives considered

- **A1. Store the upload first, then delete it when it turns out to be too large.** Rejected by R1: the body would
  reach the object store.
- **A2. Fall back to the default of 25 MB when `UPLOAD_MAX_MB` is invalid.** Rejected by R4: the service would run with
  a limit the operator did not set.

## Consequences

Negative:

- An installation whose `UPLOAD_MAX_MB` is not a whole number no longer starts (R4).

## Open points

- **O1.** How many bytes is one megabyte: 1000000 or 1048576? `@media-lead` decides. It sets the term **limit** and
  affects R1, R2, and R3.
- **O2.** What does `UPLOAD_MAX_MB=0` or a negative value do? The answers under consideration: it stops the start, or
  `0` means no limit. `@media-lead` decides. It affects R3 and R4.
- **O3.** Does any alert or log query match the text of the record in R2? If one does, the text stays in R2 as a
  published interface. If none does, R2 states only that the record gives the size of the upload and the limit in
  megabytes. `@media-lead` decides.
````

### Message to the user

I wrote one record, `docs/adr/0001-refuse-an-upload-larger-than-the-limit.md`. It is `Proposed`, because three open points are unresolved. There is no `Date` heading yet.

**Split proposed.** The notes contain two more decisions that change for other reasons, so I left them out:

- **Configuration error reporting:** `loadSettings` collects every invalid setting and returns them in one error, and `main` logs that error at `error` level before it exits. It applies to all settings, not only `UPLOAD_MAX_MB`. Should I draft it as its own record?
- **MinIO in the integration tests:** the tests move from the in-memory fake to a MinIO container. It is a decision about how the system is tested and about a dependency, so it needs its own record.

**Questions**

1. What is the account of the platform team? The file has the placeholder `<platform team account>`.
2. How many bytes is a megabyte, 1000000 or 1048576 (O1)? I did not guess, so the term **limit** has a placeholder.
3. What should `UPLOAD_MAX_MB=0` or a negative value do (O2)?
4. Does anything match the log text `file too large: got <n> MB, limit <m> MB` (O3)? If nothing does, I will cut R2 to the size and the limit, because the wording belongs in the code.
5. Did the service enforce a size limit before this change? If it did not, or if its limit differed, the record needs a Negative consequence and a rule for what an existing installation gets on upgrade.
6. Do you want a reading guide in `docs/adr/README.md`? It commits the team to ending every commit message and pull request description for code under the mapped paths with `Implements:` and `Defers:` trailers. I did not add one. Until there is one, I used the component names `upload`, `config`, and `main` as layer tags.

**Choices I made**

- **Upper bound:** I did not copy 2147483647 into the record. It is the `int32` bound that `loadSettings` happens to use, so R4 says "larger than `loadSettings` accepts for an integer setting". The bound has no schema or page of limits to cite, so I suggest adding it to a page of limits for the service's settings.
- **Confirmation tests:** the two tests in **Confirmation** are described, not named, because they do not exist yet. Add their names when they land.
- **Alternatives:** A1 and A2 follow from the notes ("before the body is stored" and "stops the service"). The notes gave no other alternatives.

**Acceptance:** once the open points are settled, the platform team has approved, and **Open points** is empty, change the status to `Accepted` and add the `Date` heading.
