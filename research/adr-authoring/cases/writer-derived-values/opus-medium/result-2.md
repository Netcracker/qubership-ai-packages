### File: docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md

````markdown
# Refuse a `POST /files` upload larger than `UPLOAD_MAX_MB` with HTTP 413 before storing it

## Status

Proposed

### Owner

`@media-lead`

### Participants and approvers

- Owner, `@media-lead`: approves R1 to R4.
- Platform team: approves R1 to R4.

## Context

`internal/upload` handles `POST /files` and stores the body of each request in an object store. Nothing in the service
limits the size of a request body that it accepts.

`internal/config` reads the settings from environment variables in `loadSettings`. `loadSettings` parses each integer
setting with `strconv.ParseInt(value, 10, 32)` and stores it in an `int32`. An integer setting therefore accepts values
up to 2147483647, and `strconv.ParseInt` returns an error for a value outside that range or for a value that is not a
number.

RFC 9110, section 15.5.14, defines status 413 (Content Too Large) for a request whose content is larger than the server
is willing to process.

## Decision

We will refuse a `POST /files` request whose body is larger than the limit set by `UPLOAD_MAX_MB` with HTTP 413, before
any part of the body is stored, and we will stop the start when `UPLOAD_MAX_MB` holds an invalid value.

### Terms

- **megabyte** (`MB`): 1048576 bytes.
- **upload size**: the number of bytes in the body of a `POST /files` request, after any chunked transfer coding is
  removed.
- **upload limit**: the size that R3 sets.
- **object store**: the store that `internal/upload` writes the files to.
- **stops the start**: the service process exits before it accepts a connection. `loadSettings` meets a rule that uses
  this outcome by returning an error, and `main` meets it by exiting on that error.

### Rules

#### Refusing an upload

- **R1** (`internal/upload`). When the upload size of a `POST /files` request exceeds the upload limit,
  `internal/upload` responds with HTTP status 413 and writes no part of the request body to the object store.
- **R2** (`internal/upload`). When `internal/upload` refuses a `POST /files` request under R1, it writes one log entry
  at `info` level with the message `file too large: got <n> MB, limit <m> MB`, where `<m>` is the upload limit in
  megabytes and `<n>` is the upload size in megabytes.

#### The `UPLOAD_MAX_MB` setting

- **R3** (`internal/config`). The upload limit is the value of the environment variable `UPLOAD_MAX_MB`, in megabytes.
  When `UPLOAD_MAX_MB` is unset, the upload limit is 25 megabytes.
- **R4** (`internal/config`). When `UPLOAD_MAX_MB` is set to a value that is not a base-10 integer from 1 to
  2147483647, the service stops the start. An empty value is not such an integer.

### Implementation notes

Adds no requirement. Where the request carries a `Content-Length` header larger than the upload limit, respond with 413
before reading the body. Otherwise, read the body through `http.MaxBytesReader` set to the upload limit, and hold it in
a buffer or a temporary file until the whole body is read. Write it to the object store only after that. Streaming the
body to the object store as it arrives cannot meet R1, because the size is known only at the end of the body.

Compute the upload limit in bytes as an `int64`. A limit of 2147483647 megabytes is 2251799812636672 bytes, which an
`int32` cannot hold.

The existing parsing in `loadSettings` already enforces the upper bound of R4. The lower bound needs a check of its
own.

Two tests in CI are planned for **Confirmation**, and they join it when they land:

- R1: a test that uploads a file one byte larger than the upload limit and expects status 413.
- R4: a test that starts the service with `UPLOAD_MAX_MB=abc` and expects it to exit.

### Justification

A limit on the upload size bounds the storage and the bandwidth that one request can use (R1, R3). Refusing the request
before writing to the object store leaves no partial or oversized object to clean up (R1). Status 413 is the status HTTP
defines for this case, so clients and proxies handle it without service-specific code (R1).

A refused upload is a client error and not a fault of the service, so the log entry uses `info` level (R2).

An invalid value of `UPLOAD_MAX_MB` stops the start, so a typo in a deployment fails at deploy time instead of running
with a limit that nobody chose (R4).

### Alternatives considered

- **A1. Stream the body to the object store and delete the object once the upload size passes the upload limit.**
  Rejected by R1: the object store receives part of the body, and a failed delete leaves it there.
- **A2. Fall back to the default of 25 megabytes when `UPLOAD_MAX_MB` holds an invalid value.** Rejected by R4: the
  service would run with a limit that differs from the one the operator set, and nothing would show it.

## Consequences

Negative:

- An installation that leaves `UPLOAD_MAX_MB` unset refuses every upload larger than 25 megabytes after the upgrade
  (R3).
- A deployment with a typo in `UPLOAD_MAX_MB`, such as `25MB`, stops the start instead of serving requests (R4).
- When a request has no `Content-Length` header, the service holds up to the upload limit of each concurrent upload in
  memory or on disk before it writes to the object store (R1).

## Open points

- **O1.** What does a megabyte mean? The answers are 1048576 bytes, which this record assumes, and 1000000 bytes. The
  answer decides the byte that the CI test for R1 adds. `@media-lead` decides. Affects the term **megabyte**, R1, R2,
  and R3.
- **O2.** If `POST /files` takes `multipart/form-data`, what does the upload size count? The answers are the whole
  request body, which this record assumes, and the bytes of the file part alone. `@media-lead` decides. Affects R1 and
  R2.
- **O3.** What happens when `UPLOAD_MAX_MB` is `0` or negative? `strconv.ParseInt` accepts both. The answers are to
  stop the start, which this record assumes, or to treat `0` as "no limit". `@media-lead` decides with the platform
  team. Affects R4.
- **O4.** Does any program, such as an alert or a dashboard query, read the message of R2? If none does, R2 keeps the
  level and the two values, and the wording moves to the code. In either case, how is `<n>` computed? A body one byte
  over a limit of 25 megabytes logs `got 25 MB` if `<n>` is rounded down, and a request with no `Content-Length` is
  refused once the service reads one byte past the limit, so its full size is unknown. The answers are to round `<n>`
  up, to log bytes instead of megabytes, or to log the bytes read when the full size is unknown. `@media-lead`
  decides. Affects R2.
````

### Message to the user

I wrote `docs/adr/0001-refuse-uploads-larger-than-upload-max-mb.md` with the status `Proposed`. The repository has no records yet, so it uses `docs/adr/` and the number 0001.

**Two notes left out of this record.** Each is a separate decision, with its own reason to change:

1. **`loadSettings` collects every invalid setting into one error, and `main` logs it at `error` level.** This covers every setting, not only `UPLOAD_MAX_MB`. This record only requires that an invalid `UPLOAD_MAX_MB` stops the start (R4).
2. **The integration tests move from the in-memory fake to a MinIO container.** This is a choice about how the service is tested, not about upload size.

Shall I write each as its own record (0002 and 0003), also with owner `@media-lead` and approved by the platform team?

**The two CI tests aren't rules.** A requirement that only asks for a test of another rule doesn't get a rule of its own. They're listed under **Implementation notes** for now and move to **Confirmation** for R1 and R4 once they land.

**These open points block acceptance.** Even with the platform team's approval, the record stays `Proposed` until O1 to O4 are answered:

- **O1:** does a megabyte mean 1048576 or 1000000 bytes? The record assumes 1048576.
- **O2:** if `POST /files` takes multipart uploads, does the limit apply to the whole request body or only the file? The record assumes the whole body.
- **O3:** is `0` or a negative `UPLOAD_MAX_MB` invalid? `strconv.ParseInt` accepts both. The record assumes they stop the start.
- **O4:** does any program read the log message `file too large: got <n> MB, limit <m> MB`? And how is `<n>` worked out?
  - Rounding down, a body one byte over 25 MB logs `got 25 MB`.
  - A request without `Content-Length` has no known full size when it's refused.

**Questions:**

1. What is the GitHub account or team handle for the platform team, so the approver line can name it?
2. The 25 MB default and the upper bound of 2147483647 are recorded as decisions. The upper bound comes from the `int32` parsing in `loadSettings`. If the team didn't choose it on purpose, should R4 give a smaller maximum instead?
3. Should I add a reading guide in `docs/adr/README.md`? It maps the rule tags (`internal/upload`, `internal/config`) to paths. It would also commit the team to ending every commit message and pull request description that touches those paths with `Implements:` and `Defers:` trailers that name the rules.
