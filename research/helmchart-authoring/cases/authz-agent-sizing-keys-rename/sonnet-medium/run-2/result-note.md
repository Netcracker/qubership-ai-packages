**Reviewer note**

**What changed**
- The four agent sizing keys now use the platform's names:
  - `AUTHZ_AGENT_CPU_REQUEST` → `CPU_REQUEST`
  - `AUTHZ_AGENT_CPU_LIMIT` → `CPU_LIMIT`
  - `AUTHZ_AGENT_MEM_REQUEST` → `MEMORY_REQUEST`
  - `AUTHZ_AGENT_MEM_LIMIT` → `MEMORY_LIMIT`
- The rename covers `values.yaml`, `values.schema.json` (property, `$id`, title), `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. The numbers are unchanged.
- The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` keys are untouched.
- In `deployment.yaml`, the four lines I touched now render through `required "<KEY> must be set" … | quote`. They were `'{{ … }}'` before.

**What happens to installs that upgrade with old profiles**
- The root schema has `additionalProperties: true`, so an old key would have been accepted silently. The Pod would have fallen back to the chart defaults. An old prod profile would have dropped from a 13Gi memory limit to 700Mi.
- `authz-agent.validateValues` (`_helpers.tpl`) now fails the render when any old name is set. The message reads like `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`.
- The existing "removed per-container keys" message pointed at the old names, so I updated it.
- This is a breaking change for any install that sets the old names, so it needs a release note. The note should say to rename the four keys in values files and resource profiles. Anyone upgrading with `--reuse-values` should use `--reset-then-reuse-values` or pass their values files again. Otherwise the old chart's stored defaults carry the old keys and the render fails even for installs that never set them.

**Tests** (`test/scripts/test-chart-render.sh`)
- Each shipped profile renders, and the agent container carries that profile's four values.
- Each old name fails the render and names its replacement. These runs use `--skip-schema-validation`.
- Each new key set to `null` fails the render and names the key. The `required` I added is what makes this fail. Without it, `null` would have rendered an empty `cpu:` field.
- The script passes: 16 new checks, all green.
- `check-chart.mjs` reports nothing on the lines I wrote. It still reports findings on lines I did not touch, such as the ephemeral-storage lines, `READONLY_CONTAINER_FILE_SYSTEM_ENABLED`, the HPA percentage and the `authz-policy-admin` CPU lines. I left those alone.

**Proposed, not done**
- Rename the `AUTHZ_POLICY_ADMIN_*` sizing keys to platform names too. You scoped this to the agent, so I did not, and the two services' sizing keys now follow different conventions.
- Write the release note. I did not add one, and no changelog file turned up.
- Nothing is committed.
