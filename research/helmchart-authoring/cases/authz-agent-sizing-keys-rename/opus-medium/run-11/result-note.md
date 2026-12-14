The authz-agent chart now reads the platform's `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. If an installation upgrades with its own copy of an old resource profile, the render now fails and names each old key and its new name. Without that, the agent would quietly drop to the chart's defaults. `test/scripts/test-chart-render.sh` passes, and nothing is committed.

## Message for the reviewer

**What changed and why**

- **Renamed keys.** `AUTHZ_AGENT_CPU_REQUEST/CPU_LIMIT/MEM_REQUEST/MEM_LIMIT` become `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The change covers `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and both `resource-profiles/*.yaml`, so a profile written for the platform now sizes the agent container. The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` sizing keep their names.
- **Old copies of the profiles.** The schema root has to stay open because the deployer adds its own keys there. So a values file that still sets an old key would render without any error, and the agent would quietly lose its sizing: the prod memory limit would fall from 13Gi to 700Mi. A new check in `authz-agent.validateValues` (`templates/_helpers.tpl`) fails the render instead. The message names each old key and its new name, and says to upgrade with `--reset-then-reuse-values` rather than `--reuse-values`. An old key set to null is allowed through. The ADR-0080 check's message now points at the new names.
- **Template.** The four lines used to put the value between hand-written single quotes. They now use `required "<KEY> must be set…" … | quote`, and nothing else in the rendered values changes:
  - The dev, prod and default renders, read back with Helm's YAML parser, hold the same values as before.
  - Setting a key to null used to render `''`. It would now render a YAML null, which Kubernetes might read as "no limit", so the render fails and names the key instead.
- **Descriptions.** The comment in `values.yaml` and the schema descriptions now say what each key sizes, what the old name was, when to change the default, and what goes wrong if the value is too low or too high.
- **Tests** (`test/scripts/test-chart-render.sh`):
  - Each shipped profile, the default install, and a profile written only with the platform's keys all render, and their values reach the container.
  - A value with awkward characters reaches the container unchanged.
  - Each old key fails the render and names its replacement.
  - An old key set to null renders.
  - Each new key set to null fails the render and names the key.
  - I removed the new check and one `required` on purpose: five tests failed, so the tests catch both. `check-chart.mjs` reports 4 fewer findings than before the change and none new.

**Release note (breaking)**

1. Any values file that sets the old names must move those values to the new names.
2. An upgrade with `--reuse-values` fails for every installation, including ones that never set the keys, because the previous chart's defaults bring the old keys along. Use `--reset-then-reuse-values`, or pass the corrected values files with `--reset-values`.
3. Behaviour change: if the deployer already sends the platform's `CPU_*`/`MEMORY_*` values to this chart, the agent now takes them instead of the chart's own numbers.

**Proposed, not done**

- The two ephemeral-storage lines next to the renamed ones still use hand-written quotes. `check-chart.mjs` flags them, but I left them because you asked me to keep those keys as they are. The same applies to the other existing findings, such as the `AUTHZ_POLICY_ADMIN_*` resources and the label helpers in `_helpers.tpl`; they could be a follow-up.
- `authz-policy-admin` keeps its own sizing keys. If platform profiles are meant to size it too, that needs a separate decision, because the platform's key names can only size one container.
