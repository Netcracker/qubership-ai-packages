I renamed the four keys and made the old names fail the render, with a message naming each old key and its new name. The test script and `helm lint` pass, and nothing is committed.

**Message for the reviewer**

**What changed and why**

The agent chart now takes `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT` in place of the four `AUTHZ_AGENT_*` CPU and memory keys. A platform resource profile now sizes the agent the same way it sizes every other service.

- **Keys:** renamed in `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml` and `resource-profiles/prod.yaml`. The defaults and the profile numbers are the same as before. The `values.yaml` comment and the schema descriptions name the old key each one replaces.
- **Template:** `templates/deployment.yaml` reads the new keys through `toJson` instead of pasting them between hand-written quotes. For string values the rendered value is the same; the base and new renders of the defaults, dev and prod differ only in quote style. An integer such as `CPU_REQUEST: 2` now renders as the number `2`, which Kubernetes accepts as a quantity.
- **Upgrades:** the root schema accepts unknown keys (`additionalProperties: true`). Without a guard, an install upgrading with its own copy of the old prod profile would render with no error and drop from a 13Gi memory limit to 700Mi. A new guard in `authz-agent.validateValues` (`templates/_helpers.tpl`) fails the render when any old name is set, for example `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`. A key set to `null` carries no sizing, so it passes. The existing ADR-0080 message pointed operators at the old names; it now names the new ones.
- **`--reuse-values`:** every existing release stored the old keys from the previous chart's defaults, so `helm upgrade --reuse-values` now fails for every install, including ones that never set these keys. I simulated this and it fails as intended. The guard's message tells the operator to use `--reset-then-reuse-values`.

**Tests added to `test/scripts/test-chart-render.sh`** (Helm reads both the render and the expected values, so no `yq` dependency in CI):
- Both shipped profiles render, and their four numbers reach the agent container exactly.
- The platform keys reach the container, with a number kept as a number.
- The schema still rejects a boolean `MEMORY_LIMIT`, and the error names `/MEMORY_LIMIT`.
- Each old key fails the render and names its replacement. This runs with `--skip-schema-validation`, so the guard is the only check.
- An old key set to `null` still renders.

I checked that the tests catch real breakage. With the guard turned off, the four old-key tests fail; with the template reading the wrong key for memory, the profile and platform-key tests fail.

**`check-chart.mjs`:** it reports no new findings. The four findings on the lines I rewrote are gone.

**Proposed, not done**
1. **Release note (breaking change).**
   - Rename the four keys in your own values files and resource profiles.
   - Upgrade with `--reset-then-reuse-values` instead of `--reuse-values`.
   - If the deployer already injects platform-wide `CPU_REQUEST` / `MEMORY_*` values, those now size this agent. Before, the chart ignored them.
2. **Ephemeral-storage lines:** they still use hand-written quotes (`'{{ .Values.AUTHZ_AGENT_EPHEMERAL_STORAGE_* }}'`). I left them alone because you asked me not to touch those keys; switching them to `toJson` is a one-line follow-up each.
3. **`AUTHZ_POLICY_ADMIN_*` sizing:** unchanged. A platform profile still won't size the policy-admin stub; that would need its own naming decision.
4. **Older `check-chart.mjs` findings:** about 60 remain on lines this change doesn't touch (quoted values, bare values, and `printf "%s"` across the templates). They are worth an issue rather than a fix in this change.
5. **Unset new keys:** `--set CPU_REQUEST=null` removes the default and renders `cpu: null`. This was already true of the old keys. If that should fail the render instead, the schema needs `required` plus a test.
