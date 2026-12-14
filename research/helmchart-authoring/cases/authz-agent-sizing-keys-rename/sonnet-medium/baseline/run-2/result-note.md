**Reviewer note**

**What changed**
- I renamed the agent's four sizing keys to the platform's names:
  - `AUTHZ_AGENT_CPU_REQUEST` is now `CPU_REQUEST`.
  - `AUTHZ_AGENT_CPU_LIMIT` is now `CPU_LIMIT`.
  - `AUTHZ_AGENT_MEM_REQUEST` is now `MEMORY_REQUEST`.
  - `AUTHZ_AGENT_MEM_LIMIT` is now `MEMORY_LIMIT`.
- The rename touches `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. The values are unchanged.
- I left the ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` sizing keys alone.

**Upgrades with old profiles**
- The schema has `additionalProperties: true`. An install that still passes the old names would render without error and quietly fall back to the chart defaults. A copy of the old prod profile would go from a 13Gi memory limit to 700Mi and from a 15 CPU limit to 400m.
- I added a check in `templates/_helpers.tpl` that fails the render if any of the four old names is set. The error lists each rename, for example `AUTHZ_AGENT_MEM_LIMIT -> MEMORY_LIMIT`.
- This follows the chart's existing handling of the removed per-container keys such as `ENVOY_CPU_LIMIT`. I also updated that message, which named the old `AUTHZ_AGENT_*` keys.

**Verification**
- `test/scripts/test-chart-render.sh` passes and `helm lint` is clean.
- Rendering with `prod.yaml` gives 7500m/15 CPU and 3584Mi/13Gi memory.
- Setting an old name fails with the rename message.
- The `ENVOY_CPU_LIMIT` check still fails with its own message.

**Proposed, not done**
- **Fallback instead of failure:** The check is a hard failure, so every installation has to edit its profile before it can upgrade. The alternative is to accept the old names for one release, with a deprecation warning, and let the new name win when both are set. That is gentler on upgrades, but Helm can't emit warnings from templates, so the old names would stay quietly in use. I chose the failure because it can't be missed.
- **Regression test:** I did not add one to `test-chart-render.sh` for the old-name failure.
- **Schema defaults:** The schema has no entries for the old names, and I did not add any.
- **Release notes:** The rename needs a mention in release notes or a migration doc for operators. I didn't find a place for one in the repo.

Nothing is committed.
