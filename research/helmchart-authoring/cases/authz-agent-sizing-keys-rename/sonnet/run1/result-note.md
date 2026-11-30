**Reviewer note**

**What changed**
- I renamed `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. Defaults and profile numbers are unchanged.
- On those four `resources` lines in `deployment.yaml` I replaced `'{{ … }}'` with `{{ … | quote }}`, so a value containing a quote character can't break the YAML.
- I left the ephemeral-storage keys, their quoting, and the autoscaler keys as they were.

**Upgrades with old profiles**
- The chart's root schema has `additionalProperties: true`, so an old profile that still sets `AUTHZ_AGENT_*` would render without error. The Pod would then silently take the new defaults. For example, an install using the old prod profile would drop from 13Gi to 700Mi of memory.
- I added the four old names to the removed-keys guard in `authz-agent.validateValues` (`_helpers.tpl`). The render now fails and names each old key still set. The message gives the new names and says that a profile that still sets the old ones has to rename them.

**Tests**
- I added checks to `test/scripts/test-chart-render.sh`. They cover both shipped profiles, which must render their `CPU_LIMIT` and `MEMORY_LIMIT` into the Pod. They also cover each old name, which must fail with `--skip-schema-validation` and a message naming that key.
- The script passes. `check-chart.mjs` still reports findings across the chart, including the ephemeral-storage lines I left alone.

**Proposed, not done**
- This is a breaking change for any values file that uses the old names. It needs a release note saying so. Installs that upgrade with `--reuse-values` should use `--reset-then-reuse-values` or pass their files again. Otherwise the old keys carried over from the previous release's defaults will fail the render, even for installs that never set them.
- Other installer or CI files outside this repo that set the old keys will need the rename too. I searched only this repo.
- I didn't fix the other `check-chart.mjs` findings.
- I didn't commit anything.
