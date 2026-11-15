# qubership-repo-essentials

This APM package provides the baseline agent setup for new Netcracker/Qubership repositories. It combines rules for
backward compatibility and tool versions with shared conventions from its APM dependencies.

The deprecated [`qubership-essentials`](../qubership-essentials/) package
remains available for existing consumers. This package states the repository
installation scope explicitly. It leaves out [`cross-review`](../cross-review/),
which needs a Codex account; depend on it directly if your repository wants
agent-run Codex reviews.

## What it includes

The package carries two rules for repositories. Keep released contracts backward compatible: a contract that consumers
can rely on in a published or deployed version keeps working, and a removal needs a new major version after at least
3 years of deprecation. For commands users run, see
[Tool versions](.apm/instructions/qubership-tool-versions.instructions.md). Neither rule is part of
`qubership-user-essentials`, which a developer installs for every repository on the machine.

Everything else comes from [`qubership-common-essentials`](../qubership-common-essentials/), the base shared with
`qubership-user-essentials`: Conventional Commits with an `Assisted-by:` trailer, `apm-authoring`,
`english-us-developer-style`, `markdown-line-length-120`, `change-description-authoring`, `docs-page-authoring`, and
`qubership-workflow-hub-usage`.

## Adding a package to the bundle

A package that belongs on a developer machine too goes to `qubership-common-essentials`. A package for repositories
only goes here: add the dependency to `apm.yml` and bump the version. Consumers pick up the new member on their next
`apm update`.
