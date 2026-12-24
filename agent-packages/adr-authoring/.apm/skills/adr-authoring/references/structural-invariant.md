# Keep the `core` projects free of dependencies on the `web` projects and on HTTP servers

## Status

Accepted

### Date

2026-03-02

## Context

The repository builds one service from Gradle projects under `core/` and `web/`. The `core` projects hold the billing
rules, and the `web` projects hold the HTTP API, built on Ktor. A `core` project depends on a `web` project for Ktor's
HTTP status type, so every build of the billing rules pulls Ktor in. Another repository builds a nightly batch job that
needs the billing rules without an HTTP server.

### Goals

- **G1**. Let the nightly batch job reuse the billing rules without shipping an HTTP server.
- **G2**. Avoid rebuilding and retesting billing when only the HTTP stack changes.

## Decision

We will keep every `core` project free of dependencies on the `web` projects and on libraries that provide an HTTP
server.

### Terms

- **core project**: a Gradle project whose directory is under `core/`.
- **web project**: a Gradle project whose directory is under `web/`.
- **depends on**: a Gradle project depends on another project or on a library when its build file declares it in any
  configuration, or when a project or a library it depends on does.
- **core-allowed-libraries**: the libraries listed in `gradle/core-allowed-libraries.txt`. R3 states what a library
  needs to join.

### Rules

#### Dependencies of the core projects

- **R1** (`core`). No core project depends on a web project.
- **R2** (`core`). A core project depends on a library from outside the repository only where the library is in
  core-allowed-libraries.

#### The allowed libraries

- **R3** (`build`). A library joins core-allowed-libraries only where no artifact on its runtime classpath provides an
  HTTP server.

### Confirmation

- **R1**: the Gradle task `:build-logic:verifyCoreDependencies`, which `./gradlew check` runs on every pull request,
  fails when the resolved dependencies of a core project include a web project.
- **R2**: the same task fails when they include a library that `gradle/core-allowed-libraries.txt` does not list.

### Implementation notes

Adds no requirement. Keep HTTP types out of `core` projects by returning domain result types from `core` projects and
mapping them to HTTP status codes at the `web` boundary. Once no `core` project depends on a `web` project, seed the
allowlist file with the remaining libraries that meet R3 before enabling the build check.

### Justification

Blocking both `web` projects and server-bearing third-party libraries keeps Ktor and any other HTTP stack off the
billing classpath, serving G1 and G2 together (R1, R2, R3). Keeping the allowlist in a repository file lets a library
join in one pull request instead of requiring a new record for each library (R2, R3).

### Alternatives considered

- **A1. Let a core project declare a web project as long as no core class imports from it.** Rejected by R1: the
  declaration still puts the web project, and Ktor with it, on the core project's classpath (G1).
- **A2. Merge the `core` and `web` projects into one project with a package per layer.** The batch job would then
  build and ship the HTTP stack (G1), and a web change would rebuild billing (G2).

## Consequences

Positive:

- A core project can be published as a library for other services, since it brings no HTTP server with it.

Negative:

- A library that brings an HTTP server on its runtime classpath, such as a client SDK with an embedded callback server,
  cannot be used in a core project (R3). In return, the batch job can use any core project without shipping a server
  (G1).

Follow-ups:

- Make the nightly batch job use `core/billing`.
