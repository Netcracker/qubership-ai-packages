**Reviewer note**

**What changed**
- The four sizing keys are renamed to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The change covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. Values and schema types are unchanged. The ephemeral-storage and autoscaler keys are untouched.
- On the four lines I rewrote in `deployment.yaml`, the old `'{{ ... }}'` quoting is now `| quote`. The ephemeral-storage lines still use the old quoting; I left them alone, so the skill's `check-chart` script would still flag them.
- **Upgrade guard:** the schema root has `additionalProperties: true`, so an install that upgrades with its own copy of an old profile would otherwise render with the chart defaults. A prod profile would silently fall from 13Gi/15 CPU to 700Mi/400m. I added a check in `authz-agent.validateValues` in `_helpers.tpl`. If any old `AUTHZ_AGENT_CPU_*` or `AUTHZ_AGENT_MEM_*` key is set, the render fails and names each old key with its replacement. The message also says to use `--reset-then-reuse-values` instead of `--reuse-values`, because the old release's defaults carry the old names.
- I updated the existing "removed keys" message in `_helpers.tpl` so it points at the new names.
- `test/scripts/test-chart-render.sh` has new checks:
  - The new keys reach `resources`, probed with values no default holds.
  - Both shipped profiles still render.
  - Each of the four old keys fails the render and names its replacement.

**Verification**
- `test-chart-render.sh` passes, and `helm lint` passes.
- I looked at the default and prod renders, and both show the expected cpu and memory values.
- I did not run `check-chart.mjs`.
- Nothing is committed.

**Proposed, not done**
- **Release note:** this is a breaking rename and needs one. It should tell operators to rename the four keys in their profiles and to avoid `--reuse-values`.
- **Closing the schema root:** I'd close it with `additionalProperties: false`, but I haven't checked whether the platform injects other keys into the root.
- **Guard removal:** once installs have migrated, the guard can be deleted.
- **Ephemeral-storage quoting:** the `'{{ ... }}'` quoting on the ephemeral-storage lines could be switched to `| quote` in a separate change.
