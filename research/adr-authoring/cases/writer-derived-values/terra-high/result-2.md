### File: docs/adr/0001-limit-upload-size.md

````markdown
# Limit the size of uploaded files

## Status

Proposed

## Context

`internal/upload` handles `POST /files`. The service reads settings from environment variables.

## Decision

We will limit upload size using a configurable setting and refuse uploads that exceed it before storing their bodies.

### Rules

#### Upload limit

- **R1** (`internal/config`). `UPLOAD_MAX_MB` sets the upload size limit in megabytes. When the setting is absent, the
  limit is 25 MB.
- **R2** (`internal/upload`). When a file submitted to `POST /files` exceeds the configured upload size limit, the
  service returns HTTP 413 without storing the file body.
- **R3** (`internal/upload`). When the service refuses a file under R2, it logs an `info`-level message identifying
  the file size and the configured limit.
- **R4** (`internal/config`, `main`). When `UPLOAD_MAX_MB` is not a number or exceeds its supported range, the service
  exits before serving requests.

## Consequences

Negative:

- Clients uploading files above the configured limit receive HTTP 413 instead of having those files stored (R2).

## Open points

- **O1.** Does one MB mean 1000000 bytes or 1048576 bytes for `UPLOAD_MAX_MB`? The platform team decides. This affects
  R1 and R2, including the boundary for refusing an upload.
- **O2.** Does a program match the exact upload refusal log text, or is the text for people to read? The platform team
  decides. This affects whether R3 must preserve `file too large: got <n> MB, limit <m> MB` as an interface.
````

### Message to the user

The platform team’s approval is recorded in the meeting notes, but the ADR remains Proposed until the open points are resolved.

Please add the `int32` range for `UPLOAD_MAX_MB` to a system limits page; the maximum is 2147483647. The ADR leaves that implementation-derived bound out of its rules.

The exact refusal log wording is omitted from the rule unless a program matches it. The planned CI checks for an upload one byte over the limit and for `UPLOAD_MAX_MB=abc` can be added to Confirmation when they exist.

The settings-wide requirement to collect every invalid setting into one error and log it at `error` level is broader than the upload decision. The move from the object-store fake to a MinIO container is also a separate testing decision. Should each have its own ADR?

Should the repository add an ADR reading guide? It would require changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
