# qubership-user-essentials

Umbrella APM package with the Qubership agent setup for a global user workspace. Install it once per developer machine
so your agent uses the same baseline across repositories.

Use this package for new user-workspace installations. The deprecated
[`qubership-global-essentials`](../qubership-global-essentials/) package remains available with its original dependency
set for existing consumers. This package nests [`qubership-common-essentials`](../qubership-common-essentials/), the
base it shares with [`qubership-repo-essentials`](../qubership-repo-essentials/), and adds the packages that only make
sense user-wide. The backward-compatibility rule of `qubership-repo-essentials` is left out, because it does not hold in
every repository a developer opens.

## Install

Register the marketplace first:

```sh
apm marketplace add Netcracker/qubership-ai-packages
```

Then choose the agent harnesses you use and install the package globally. This example uses the default Qubership
targets; replace `--target` with the harnesses you use:

```sh
apm install qubership-user-essentials@qubership-ai-packages --target claude,codex,cursor -g
apm compile -g
```

`apm install -g` does not write user-scope root context files. Run `apm compile -g` after installing this package so
global instructions reach targets that read files such as `~/.codex/AGENTS.md` or `~/.claude/CLAUDE.md`. See the
[APM compile guide](https://microsoft.github.io/apm/producer/compile/) and the placement discussion in
[microsoft/apm#1807](https://github.com/microsoft/apm/issues/1807).

## What it pulls in

- [`qubership-common-essentials`](../qubership-common-essentials/) — the shared baseline: commit-message conventions,
  `apm-authoring`, `english-us-developer-style`, `markdown-line-length-120`, `change-description-authoring`,
  `docs-page-authoring`, and `qubership-workflow-hub-usage`.
- [`qubership-agent-support-pr`](../qubership-agent-support-pr/) — create a PR that adds Qubership baseline agent
  support to a repository.
- [`triage-dependency-prs`](../triage-dependency-prs/) — triage failing checks on Renovate and Dependabot PRs.
- [`enable-renovate-automerge`](../enable-renovate-automerge/) — enable Renovate automerge behind a real required
  check.
- [`adr-authoring`](../adr-authoring/) — write Architecture Decision Records that follow the Qubership ADR contract.
- [`javadoc-authoring`](../javadoc-authoring/) — what a doc comment says, and in which order, in Java, Kotlin,
  Groovy, and Scala.
- [`jsdoc-authoring`](../jsdoc-authoring/) — the same for JSDoc and TSDoc comments in JavaScript and TypeScript.
- [`godoc-authoring`](../godoc-authoring/) — the same for Go doc comments and inline comments.
- [`rustdoc-authoring`](../rustdoc-authoring/) — the same for Rust doc comments and inline comments.
- [`pythondoc-authoring`](../pythondoc-authoring/) — the same for Python docstrings and inline comments.
- [`problem-report-authoring`](../problem-report-authoring/) — what a bug report, a feature request, or a problem
  message to a colleague establishes and says, before anyone else has to act on it.
- [`agent-instruction-authoring`](../agent-instruction-authoring/) — what a skill, an `AGENTS.md`, or a rule file
  tells an agent, and how to change one after a failed case without adding a patch for that case. A repository that
  installs `apm-authoring`, alone or through `qubership-repo-essentials`, gets it too.
- [`telemetry-authoring`](../telemetry-authoring/) — which signal an event owes (a log record, a metric, a span, or
  nothing), what it carries, and what a library may not decide for its host; and what the text of an error tells a
  reader who holds nothing else.
- [`test-authoring`](../test-authoring/) — which tests a change owes, at which level, and how each is shown able to
  fail.
- [`final-review`](../final-review/) — a fresh-context check of a finished change before the commit: comments
  against code, claimed cases against named tests.
- [`helmchart-authoring`](../helmchart-authoring/) — what a Helm chart change keeps working for an install that
  upgrades with its own values files, and a script that reads the chart's templates for values rendered without a
  function that fixes their YAML type.

## Adding a package to the bundle

A package that belongs in repositories too goes to `qubership-common-essentials`. A package for developer machines only
goes here: add the dependency to `apm.yml` and bump the version. Consumers pick up the new member on their next `apm update`.
