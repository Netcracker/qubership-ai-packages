The four sizing keys are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. An upgrade with an old `AUTHZ_AGENT_*` sizing key now fails the render, naming the key.

`test/scripts/test-chart-render.sh` passes. The default, dev and prod profiles render the expected resources. I did not commit.

**What changed** (in `helm-templates/authz-agent`)
- **Rename:** the keys are renamed in `values.yaml`, `values.schema.json` (including `$id`, title and description), `resource-profiles/dev.yaml` and `prod.yaml`, and `templates/deployment.yaml`. The values are unchanged.
- **Rendering:** the four resource lines in `deployment.yaml` now use `| toJson` instead of hand-quoted `'{{ … }}'`, as the skill requires. The strings render as before, and a numeric value such as `MEMORY_LIMIT=1000000000` renders as a plain integer (the old quoted form could print `1e+09`).
- **Old profiles:** the root schema has `additionalProperties: true`, so an old profile carrying `AUTHZ_AGENT_CPU_LIMIT: "15"` would otherwise render with the new defaults. A prod profile limited to 13Gi would drop to 700Mi without any error. I added the four old names to the removed-keys guard in `authz-agent.validateValues` (`_helpers.tpl`), which already did this for the five-container keys. The message names each old key that is set and its replacement.
- **Tests:** `test/scripts/test-chart-render.sh` has two new checks. The prod profile's values must reach the container's `resources`. Each of the four old keys must fail the render with a message naming it.

**Upgrade impact for the release note**
- This is a breaking change. An install that passes its own copy of the old resource profile fails on upgrade until it renames the four keys.
- Installs on `--reuse-values` keep the old keys from the previous release and fail too. They should use `--reset-then-reuse-values`, or `--reset-values` with their corrected files.
- An install that never set these keys is unaffected.

**Proposed, not done**
- The new key names are global, so another chart or the platform could set `CPU_REQUEST` and `MEMORY_LIMIT` for `authz-agent`. That is presumably the point of the rename, but it means a platform-wide profile now sizes the agent. `AUTHZ_POLICY_ADMIN_*` keeps its own names, per your scope.
- I did not rename the ephemeral-storage keys, as you asked.
- `check-chart.mjs` still flags `quoted-interpolation` on the two ephemeral-storage lines and `bare-value` on `READONLY_CONTAINER_FILE_SYSTEM_ENABLED`. These lines were already there and I did not touch them. They are worth a separate change.
- I did not check the repo's docs and README for mentions of the old names, apart from the chart files. A grep for `AUTHZ_AGENT_(CPU|MEM)` outside the chart found nothing.
- I did not add the render-twice check or a null/wrong-type schema test for the new keys. The schema type for these keys is unchanged (`integerOrString`).
