### File: docs/adr/0001-refuse-uploads-over-size-limit.md

````markdown
# Refuse uploads larger than a configurable size limit

## Status

Proposed

## Context

The service stores files that users upload with `POST /files`, and it writes them to an object store. It reads its
settings from environment variables at start.

A request can declare the size of its body in `Content-Length`. A request with chunked transfer encoding declares no
size, so the service learns the size only by reading the body.

## Decision

We will refuse an upload that is larger than a limit set by the operator, before any of it is stored.

### Terms

- **upload**: the body of one `POST /files` request. Its size is the number of bytes in that body after any transfer
  encoding is removed.
- **limit**: the largest upload size that the service accepts. R2 states how it is set.
- **megabyte**: `<bytes per megabyte>` bytes.
- **stops the start**: the process exits before it serves a request. The code that reads the settings meets this by
  returning an error to `main`.

### Rules

#### Refusing an upload

- **R1** (`upload`). `POST /files` responds with HTTP 413 to an upload larger than the limit, whether or not the request
  declares its size, and writes no byte of that upload to the object store.
- **R4** (`upload`). When `POST /files` refuses an upload because it is larger than the limit, the service writes a log
  record at `info` level that gives the size of the upload and the limit. If the request declares no size, the record
  gives the number of bytes read before the refusal instead of the size.

#### Setting the limit

- **R2** (`config`). The environment variable `UPLOAD_MAX_MB` sets the limit in megabytes. An installation that does not
  set `UPLOAD_MAX_MB`, including one upgraded from an earlier version, gets a limit of 25 megabytes.
- **R3** (`config`, `main`). A value of `UPLOAD_MAX_MB` that is not an integer, or that is too large for the type of the
  setting, stops the start.

### Implementation notes

Adds no requirement.

- Compare `Content-Length` with the limit first, so that an upload with a declared size is refused without reading its
  body.
- For a request that declares no size, read at most one byte more than the limit into temporary storage, and write to
  the object store only once the size is known.
- Convert the setting to `int64` before multiplying it by the number of bytes in a megabyte. The product can overflow an
  `int32`.
- Log the sizes in bytes, or with enough precision to tell them apart. In whole megabytes, an upload one byte over the
  limit can appear to have the same size as the limit.

## Consequences

Negative:

- After an upgrade, clients of an installation that does not set `UPLOAD_MAX_MB` get HTTP 413 for uploads larger than 25
  megabytes (R1, R2). An operator who needs larger uploads has to set the variable.
- An upload with no declared size has to be held outside the object store until its size is known (R1). This uses
  temporary storage up to the limit for each such request, and in return no part of a refused upload is stored.

## Open points

- **O1.** Is a megabyte 1000000 bytes or 1048576 bytes? The answer sets the default limit to 25000000 or 26214400 bytes.
  The platform team decides. Affects R1, R2, and R4.
- **O2.** Does the limit apply to the whole request body or only to the file inside it? The record assumes the whole
  body. The two differ if `POST /files` accepts `multipart/form-data`, where the body also holds part headers and
  boundaries. The platform team decides. Affects R1 and R4.
- **O3.** What does the log record give for a refused upload with no declared size? The record assumes the number of
  bytes read before the refusal. The alternative is to give only the limit and state that the size is unknown. The
  platform team decides. Affects R4.
````

### Message to the user

I drafted ADR-0001, which covers the upload size limit. It is `Proposed` even though the platform team approves, because three open points block `Accepted`.

**Questions that block acceptance**

1. ADR-0001 O1: is a megabyte 1000000 or 1048576 bytes? The test for one byte over the limit depends on the answer.
2. ADR-0001 O2: does the limit apply to the whole request body, as I assumed, or only to the file inside it?
3. ADR-0001 O3: what should the log give when a refused request declares no size? I assumed the number of bytes read before the refusal.

**Two decisions that need their own records**

- **Reporting all invalid settings in one error, logged by `main` at `error` level.** This applies to every setting, not only `UPLOAD_MAX_MB`.
- **Moving the integration tests from the in-memory fake to a MinIO container.** This is about how the whole service is tested, and it can change independently of the limit.

Do you want me to draft these two records?

**What I left out of the record**

- **The maximum of 2147483647.** It comes from the `int32` type, and nobody chose it as a limit. ADR-0001 R3 covers a value that is too large without giving the number. I suggest documenting it on a page of limits, such as `docs/limits.md`: "`UPLOAD_MAX_MB`: at most 2147483647, because the setting is stored as an `int32`".
- **The exact log text.** ADR-0001 R4 fixes the level and the information in the record, and the wording belongs in the code. In whole megabytes, `file too large: got <n> MB, limit <m> MB` can show the same number twice for an upload just over the limit. Will any alert or script match this text? If so, it should go back into the rule.
- **The two CI tests.** They check ADR-0001 R1 and ADR-0001 R3 and are not decisions themselves. Add them under **Confirmation** once they exist; the section is absent until then.
- **The owner and approvers.** The repository has no convention that asks for these fields, so `@media-lead` and the platform team's approval are not recorded as metadata. Do you want your records to have them?

**Other questions**

- Why is the limit needed, and why 25? The notes give no reason, so the record has no **Justification**.
- Did you consider other options, such as enforcing the limit in a reverse proxy? If so, I can add them with the reasons they lost.
- Should `UPLOAD_MAX_MB` accept zero or a negative number? The notes don't cover this. As written, zero refuses every non-empty upload, and a negative value refuses every upload.
- Do you want a guide in `docs/adr/README.md` so that changes are checked against the numbered rules? It would commit the team to ending the commit message and pull request description of every change to the code it covers with `Implements:` and `Defers:` trailers, where the change brings a rule or leaves one out. I have not added one.
