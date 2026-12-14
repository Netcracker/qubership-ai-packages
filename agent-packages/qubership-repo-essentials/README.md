# qubership-repo-essentials

This APM package provides the baseline agent setup for new Netcracker/Qubership repositories. It combines rules for
commit messages and tool versions with shared conventions from its APM dependencies.

The deprecated [`qubership-essentials`](../qubership-essentials/) package
remains available for existing consumers. This package states the repository
installation scope explicitly. It leaves out [`cross-review`](../cross-review/),
which needs a Codex account; depend on it directly if your repository wants
agent-run Codex reviews.

## What it includes

The package requires Conventional Commits and an `Assisted-by:` trailer in commit messages. For commands users run,
see [Tool versions](.apm/instructions/qubership-tool-versions.instructions.md).

The package includes these dependencies:

- [`apm-authoring`](../apm-authoring/) — guidelines for authoring APM packages
  (instructions, skills, prompts, agents, hooks).
- [`english-us-developer-style`](../english-us-developer-style/) —
  American-English style for developer-facing text.
- [`markdown-line-length-120`](../markdown-line-length-120/) — Markdown drafting
  rules for repositories that pin markdownlint `MD013.line_length` to 120.
- [`change-description-authoring`](../change-description-authoring/) — structure
  and content rules for commit messages, pull request descriptions, and changelog
  entries.
- [`docs-page-authoring`](../docs-page-authoring/) — structure and content rules
  for README files and other documentation pages.
- [`qubership-workflow-hub-usage`](https://github.com/Netcracker/qubership-workflow-hub/tree/main/agent-packages/qubership-workflow-hub-usage)
  — conventions for GitHub Actions workflows built on qubership-workflow-hub.

## Adding a package to the bundle

Add the dependency to `apm.yml` and bump the version. Consumers pick up the new
member on their next `apm update`.
