The four sizing keys now use the platform's names, and a values file that still sets an old name fails the render instead of falling back to the defaults. I haven't committed anything. `test/scripts/test-chart-render.sh` passes, including the new checks below.

**What changed**
- **Renamed keys:** `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json` (including the titles and `$id`s), `resource-profiles/dev.yaml` and `resource-profiles/prod.yaml`, and the Deployment's `resources` block. The values are unchanged and the rendered resources are identical.
- **Ephemeral-storage and autoscaler keys:** I left them as they were.
- **Render of the four fields:** They now render with `| toJson` instead of hand-written quotes. A value like `15` or `7500m` comes out as before, and a number like `2` now renders as `cpu: 2` instead of a quoted string. Kubernetes accepts both.
- **Upgrade guard:** Without a guard, an old profile would have rendered with the defaults. A prod install carrying `AUTHZ_AGENT_MEM_LIMIT: 13Gi` would have dropped to 700Mi without any warning. The root schema is open (`additionalProperties: true`), so the schema can't catch this. I added the old names to `authz-agent.validateValues` in `_helpers.tpl`, which the Deployment always includes. It fails the render and names each old key with its replacement, for example `AUTHZ_AGENT_CPU_LIMIT (now CPU_LIMIT)`. I also updated the existing ADR-0080 failure message so it points at the new names.
- **Tests in `test-chart-render.sh`:**
  - Each of the four old keys fails the render, with the schema skipped so the guard is the only check, and the message names the new key.
  - `CPU_LIMIT` and `MEMORY_LIMIT` reach the container resources.
  - The dev and prod profiles still render.

**For the reviewer**
- **This is a breaking change.** Every install that carries its own copy of the old profiles fails the upgrade until it renames the four keys. I chose a failure over a silent drop to the 700Mi memory limit and 400m CPU limit.
- **`--reuse-values`:** It fails the render for every install, including ones that never set these keys, because it carries the old chart's `AUTHZ_AGENT_*` defaults forward. The error message says to use `--reset-then-reuse-values`.
- **Release note (not written, I haven't done this):** It should name the four old and new keys and say to use `--reset-then-reuse-values` instead of `--reuse-values`. I'm proposing it, not writing it.
- **Left alone:** `check-chart.mjs` reports quoted-interpolation and printf findings elsewhere in the chart. In `deployment.yaml` that includes the ephemeral-storage lines I was told to leave alone. These findings were already there and are untouched. They should go in an issue.
- **Not checked:** I didn't check whether any external deployer config, such as a parameter UI or a platform profile, still uses the old names. Nothing else in the repo references them.
