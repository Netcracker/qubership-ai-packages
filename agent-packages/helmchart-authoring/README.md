# helmchart-authoring

An APM package for agents that write, edit, or review a Helm chart: its templates, helpers, values files, and values
schema. It keeps deployment conventions in one place, so that a chart, its review, and the decision records of the
application it deploys do not each restate them.

## What it governs

- How a template renders a scalar into YAML: `quote`, `int`, `int64 | quote`, `toYaml | nindent`, `toJson`, and
  `required`, never a value pasted between hand-written quotes or left bare, with a script that checks the
  templates for it.
- Joining a base URL from the values with a path, in one helper.
- Mounts: a directory that the application reads whole and checks for unknown entries comes from a ConfigMap, a
  Secret, or a projected volume where the application skips names that start with a dot and follows symlinks, and
  otherwise from `subPath`, never from the root of a file system on a disk volume, where `lost+found` lives; one source
  for a mounted path; when a mounted file changes under a running container; what rolls the Pods.
- Values keys: every documented key reaches a template, a removed or renamed key fails the render, partial overrides
  are maps rather than lists, a key's comment and schema description change with the template, and a default that
  changes meaning is a breaking change.
- A check in the chart does not replace the application's own validation.
- The render tests a chart owes: every `fail` guard, every shipped values file, every toggle branch.

## Contents

- `.apm/instructions/helmchart-authoring.instructions.md`: the trigger. It loads on `Chart.yaml`, `values.schema.json`,
  a `.yaml`, `.yml`, `.tpl`, `.json`, or `.txt` file under a `templates/` directory, and values files named
  `values*.yaml`, `values*.yml`, `*-values.yaml`, or `*-values.yml`; a values file under another name, such as
  `ci/production.yaml`, does not load it. APM deploys it as a path-scoped rule, which Claude Code reads from
  `.claude/rules/`.
- `.apm/skills/helmchart-authoring/SKILL.md`: the rules.
- `.apm/skills/helmchart-authoring/scripts/check-chart.mjs`: the template check of §1 and §2, on Node alone; its tests
  are in `tests/helmchart-authoring/`.

## Pairs with

- [`adr-authoring`](../adr-authoring/): a decision record about what an operator can configure through a chart's
  values.
- [`test-authoring`](../test-authoring/): which tests a chart change owes.
- [`telemetry-authoring`](../telemetry-authoring/): what a `fail` or `required` message carries.
- `qubership-templates-guide` and `qubership-workflow-conventions` from
  [`qubership-workflow-hub-usage`](https://github.com/Netcracker/qubership-workflow-hub/tree/main/agent-packages/qubership-workflow-hub-usage):
  the CI workflows that lint, test, and release a chart.
- [`change-description-authoring`](../change-description-authoring/): the release note of a breaking change to the
  values.
- The developer-style skill of the language the text is written in (`english-developer-style` for English) owns the
  wording of comments, schema descriptions, and `fail` messages.

## Install

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/helmchart-authoring --target claude
```

`--target` names the harness to deploy to (`claude`, `codex`, `cursor`, and others); a project that sets `targets:` in
its `apm.yml` can leave it out. Or add the package to your `apm.yml` by hand:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/helmchart-authoring#<ref>
```

Replace `<ref>` with the release tag, branch, or commit SHA you want to pin.

Then run `apm install` and `apm compile`.
