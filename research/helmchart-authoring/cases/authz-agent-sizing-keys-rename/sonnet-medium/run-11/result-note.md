**Review note: rename the agent's CPU and memory keys to the platform's names**

**What changed**
- `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEM_REQUEST` and `MEM_LIMIT`. The rename covers `values.yaml`, `values.schema.json`, both resource profiles and `templates/deployment.yaml`. The ephemeral-storage and autoscaler keys are untouched.
- The four resource lines in `deployment.yaml` now render with `| quote` instead of hand-written quotes. The rendered values are unchanged.
- The four schema descriptions now say when to raise the value and what goes wrong otherwise: a Pod stuck Pending, CPU throttling, or an OOMKill. They also note the old name.

**Upgrade behavior**
- The root schema has `additionalProperties: true`, so an old profile that still sets the old names would render without any error. The agent would silently fall back to this chart's defaults (700Mi memory limit, 400m CPU limit). An install using the old prod profile would drop from 13Gi to 700Mi.
- I added a guard to `authz-agent.validateValues`, next to the existing removed-key guard. A values file that sets any old name now fails the render with a message like `AUTHZ_AGENT_MEM_LIMIT (now MEM_LIMIT)`. I did not add a fallback that accepts both names, because that would keep two spellings alive.
- I updated the existing removed-key message so it points to the new names.

**Tests**
- `test/scripts/test-chart-render.sh` now renders `dev.yaml` and `prod.yaml` and checks the memory limit reaches the Pod.
- It also sets each old key and checks the render fails naming the new one.
- The script passes. `helm lint` is clean.
- I did not run `--reuse-values` or `--reset-then-reuse-values`, since there is no cluster.

**Needs a release note (not written)**
- This breaks any install that sets the old keys. Operators have to rename them in their own profiles.
- `--reuse-values` keeps the old release's values, which include the old keys. Every install upgrading that way will fail the render, even ones that never set them. Those operators need `--reset-then-reuse-values`, or `--reset-values` with their corrected files. The error message says this.
- Platform profiles that already use the bare names will now take effect. Before this change they were ignored.

**Proposed, not done**
- `check-chart.mjs` still reports three findings on lines I did not touch: the two hand-quoted ephemeral-storage lines and the bare `READONLY_CONTAINER_FILE_SYSTEM_ENABLED`. They were there before this change, so I left them alone. They could go in a separate change.
- The `resource-profiles/*.yaml` comments still describe the agent's numbers as "not a measurement". I left them as they were.
- I did not commit anything.
