**Reviewer note**

**What changed**
- I renamed `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. The defaults and numbers are unchanged. The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` sizing keys are untouched.
- In `deployment.yaml`, the four renamed fields now render through `| quote` instead of hand-written single quotes. For ordinary values like `350m` the output is the same scalar.

**Upgrade behavior**
- Installations upgrade with their own copies of the old profiles. The schema has `additionalProperties: true`, so an old key would have been accepted and ignored. A prod install would then have dropped to the 700Mi default limit without any error.
- I added the four old names to the existing removed-keys guard in `authz-agent.validateValues` (`_helpers.tpl`). A values file that still sets one now fails the render. The error names the old key and the four new names.
- This is a breaking change for those installs, so it needs a release note. Operators must rename the keys in their profiles. Anyone upgrading with `--reuse-values` should use `--reset-then-reuse-values` or pass their values files again. Otherwise the old chart's stored defaults carry the old keys and every render fails.

**Tests** (`test/scripts/test-chart-render.sh`)
- New values reach the manifest. Each old key fails the render and the error names it and `MEMORY_LIMIT`. The dev and prod profiles render.
- `test-chart-render.sh` passes. The new checks all ran, and each old-key check asserts text from the guard's own message.
- I didn't run `check-chart.mjs` over the whole chart. I ran it filtered to deployment lines that mention the new keys and it reported nothing there. Other findings in the chart, if any, were not reviewed.

**Proposed, not done**
- The ephemeral-storage lines in `deployment.yaml` still use hand-written quotes. You asked me to leave those keys alone.
- The same applies to the `AUTHZ_POLICY_ADMIN_*` sizing keys, which don't match the platform names either.
- I didn't add a schema `deprecated` entry or write a release note.
- I didn't commit anything.
