The checker's remaining findings are on lines I didn't change: the ephemeral-storage lines and `readOnlyRootFilesystem`. I've left them as they were.

**Message for the reviewer**

**What changed**
- I renamed four keys to the platform's names: `AUTHZ_AGENT_CPU_REQUEST` is now `CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT` is `CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` is `MEMORY_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` is `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. The defaults and values are unchanged.
- The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` keys are untouched.
- On the four lines I had to edit in `deployment.yaml`, I replaced the hand-quoted `'{{ ... }}'` with `| toJson`. The values stay strings or integers, and a number like `1000000` can't turn into `1e+06`.

**Upgrade behavior**
- The schema root has `additionalProperties: true`, so I couldn't close it. An install that upgrades with its own old resource profile would have rendered with no error and fallen back to the chart's defaults (350m CPU, 700Mi memory). A prod install with a 13Gi limit would have dropped to 700Mi.
- `authz-agent.validateValues` in `_helpers.tpl` now fails the render if any of the four old keys is set. The message names each old key and its replacement.
- I also updated the existing guard's message, which pointed at the old names.
- The release note should say two things. Rename the keys in your own profiles. If you upgrade with `--reuse-values`, the old keys stay in the release and fail the render for every install, including ones that never set them, so use `--reset-then-reuse-values`, or `--reset-values` with corrected files.

**Tests** (`test/scripts/test-chart-render.sh`; the full script passes)
- Each of the four new keys, set to a non-default value, reaches the container's `resources`.
- Each of the four old keys fails the render, and the error names the replacement key.
- Both shipped profiles render, and the prod profile's 13Gi and 15 CPU values reach the container.

**Proposed, not done**
- Fix the existing checker findings in `deployment.yaml`: the two ephemeral-storage quotes, and `READONLY_CONTAINER_FILE_SYSTEM_ENABLED` rendered bare. They were out of scope.
- Write the release note with the upgrade steps above.
- Check whether the deployer's own profile files, outside this repository, still use the old names.

I did not commit anything.
