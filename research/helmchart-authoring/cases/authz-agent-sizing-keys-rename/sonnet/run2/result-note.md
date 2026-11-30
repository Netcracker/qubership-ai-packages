The four sizing keys are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. Nothing is committed. `test/scripts/test-chart-render.sh` passes, `helm lint` is clean, and `check-chart.mjs` reports nothing on the lines I wrote.

**What changed** (all under `helm-templates/authz-agent` unless noted)
- **Keys:** I renamed them in `values.yaml`, `values.schema.json` (property names, `$id`s and titles), `resource-profiles/dev.yaml` and `resource-profiles/prod.yaml`. The values are unchanged. The ephemeral-storage and autoscaler keys are untouched.
- **Template:** `templates/deployment.yaml` reads the new keys. I switched those four lines from hand-written quotes to `| quote`. The rendered output is `cpu: "350m"` where it was `'350m'`, which is the same string.
- **Old keys now fail the render:** the schema has `additionalProperties: true`, so an installation's own copy of an old profile would otherwise render with this chart's defaults and drop the prod memory limit from 13Gi to 700Mi. `authz-agent.validateValues` now fails on any old `AUTHZ_AGENT_CPU_*` or `AUTHZ_AGENT_MEM_*` key. The message names the replacement, for example `AUTHZ_AGENT_MEM_LIMIT was renamed to MEMORY_LIMIT`. It also says that an upgrade with `--reuse-values` should use `--reset-then-reuse-values` or pass the values files again. The existing "five containers" guard message pointed at the old names, so I updated it to the new ones.
- **Tests:** `test/scripts/test-chart-render.sh` now has these checks:
  - The prod profile's sizing reaches the container.
  - The dev profile renders.
  - Each of the four old keys fails with a message naming its replacement.

**Proposed, not done**
- **Release note:** this breaks existing installs. They must rename the four keys in their profiles, and nothing in the repo carries a release note for it.
- **Unmarked lines:** `check-chart.mjs` still reports three older lines I didn't touch. The two ephemeral-storage lines in `deployment.yaml` are in quotes, and `READONLY_CONTAINER_FILE_SYSTEM_ENABLED` is rendered bare. I left them because you said to leave the ephemeral-storage keys alone.
- **Schema pattern:** `integerOrString` has no pattern. A large plain-integer byte count written as a number in a values file would render in exponent form through `quote`. Quantity strings such as `13Gi` are unaffected.
