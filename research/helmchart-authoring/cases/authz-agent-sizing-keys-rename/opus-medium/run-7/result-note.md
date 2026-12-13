I renamed the four keys to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`, so a platform resource profile now sizes the agent container. An install that still passes an old profile now stops at render time with a message naming the old keys, instead of quietly taking the chart's defaults. Nothing is committed. `test/scripts/test-chart-render.sh` passes with the new checks, `helm lint` is clean, and the rendered default and prod output matches the base commit apart from the randomly generated token.

**Message for the reviewer**

**What changed**
- **Rename:** `AUTHZ_AGENT_CPU_REQUEST` → `CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT` → `CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` → `MEMORY_REQUEST`, `AUTHZ_AGENT_MEM_LIMIT` → `MEMORY_LIMIT`. This covers `values.yaml`, `values.schema.json`, both shipped profiles and `templates/deployment.yaml`. The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` keys are unchanged.
- **Old profiles fail loudly.** The schema has to accept unknown top-level keys because Cloud-Deployer adds its own, so on its own the chart would accept the old names and ignore them. An install upgrading with its own copy of the old prod profile would then drop from a 13Gi memory limit to the 700Mi default without any warning. So I added a check to the existing `authz-agent.validateValues` helper in `_helpers.tpl`. If any old key is set, the render fails and names it with its replacement, for example `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`. The older ADR-0080 failure message, which pointed operators at the `AUTHZ_AGENT_*` names, now points at the new ones.
- **How the values render:** the four lines now go through `quote` instead of a value pasted between quotes, which the skill's checker reported on all four. Setting one of the keys to null leaves that one request or limit out of the container, because Kubernetes accepts a container with no CPU limit and some platform profiles don't set one. The schema allows null for these four keys. Before, a null rendered `''`, which Kubernetes rejects when the manifest is applied.
- **Documentation:** the comment in `values.yaml` and the schema descriptions give the old names, what null does, and what a wrong value looks like (OOMKilled restarts, CPU throttling, or a Pod stuck Pending).
- **Tests** (added to `test/scripts/test-chart-render.sh`, which reads the render with Helm's own YAML parser):
  - both shipped profiles render and their values reach the container exactly as written;
  - each key reaches its own field;
  - null on a key leaves out only that entry;
  - the schema rejects a boolean, naming the key;
  - each old key, and a copy of the prod profile using the old names, fails with the rename message.

  With the guard turned off, 5 of these checks fail.

**Release note needed (breaking change for an install's own values files)**
- Rename the four keys in your own values files. Until you do, the render fails and names them.
- If you upgrade with `--reuse-values`, use `--reset-then-reuse-values` instead. `--reuse-values` keeps the old chart's defaults, which include the old keys, so the render fails for every such install, including ones that never set them.

**Proposed, not done**
- The `AUTHZ_POLICY_ADMIN_*` sizing keys and the two ephemeral-storage keys keep their names, as asked. They also still paste their values between quotes, which the checker reports. I left those existing findings alone because I didn't touch those lines.
- The checker's other findings on lines I didn't touch are unchanged from the base commit.
- I wrote the rename as a guard on the old keys and didn't add an ADR. If you want one next to authz-agent-ADR-0080, it would record that the agent's sizing follows the platform's names.

One clean-up: I accidentally created a stray `.json` file in the repository root while comparing renders, and deleted it.
