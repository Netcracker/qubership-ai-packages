I renamed the four keys to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. A values file that still sets an old name now fails the render and says which new key replaces it, so no install drops to the chart's defaults without warning. `test/scripts/test-chart-render.sh` passes, with 26 new checks, and nothing is committed.

## Message for the reviewer

**What changed**

- **The rename** (`deployment.yaml`, `values.yaml`, both resource profiles, `values.schema.json`):
  - `AUTHZ_AGENT_CPU_REQUEST` becomes `CPU_REQUEST`
  - `AUTHZ_AGENT_CPU_LIMIT` becomes `CPU_LIMIT`
  - `AUTHZ_AGENT_MEM_REQUEST` becomes `MEMORY_REQUEST`
  - `AUTHZ_AGENT_MEM_LIMIT` becomes `MEMORY_LIMIT`

  Now a platform resource profile sizes the agent container directly. The `AUTHZ_AGENT_EPHEMERAL_STORAGE_*` keys, the `HPA_*` keys and the `AUTHZ_POLICY_ADMIN_*` keys keep their names.
- **Upgrades with old profiles.** The chart's schema accepts any extra key at the top level, so a copy of the old prod profile would still render. The agent would silently get the dev defaults: 400m CPU and a 700Mi memory limit, instead of 15 CPUs and 13Gi. I added a guard in `authz-agent.validateValues` (`_helpers.tpl`) that fails the render for each old key that is set, for example `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`. It works the same way as the existing guard for the keys removed in ADR-0080, and I updated that guard's message to the new names.
- **Rendering of the four lines.** I rewrote them, so I also fixed how they render. Each is now `{{ required "<KEY> must be set: …" .Values.<KEY> | toJson }}` instead of hand-written quotes. Setting a key to `null` used to render `''`, which the API server rejects; it now fails at render and names the key.
- **Descriptions.** The schema descriptions and the `values.yaml` comment now say:
  - when to raise each value;
  - what goes wrong if it's too low (throttling, latency and probe timeouts for CPU; OOMKilled for memory; Pod stuck Pending for a request no node can fit);
  - that the keys size only the agent container, not authz-policy-admin;
  - what the old names were.
- **Tests** (`test-chart-render.sh`, which CI already runs):
  - The default values and both shipped profiles reach the container with the expected values, read with Helm's own YAML parser rather than grep.
  - Setting each new key changes the render.
  - Each old key fails the render, and the message names its replacement.
  - Each new key set to `null` fails with its `required` message.
  - Each new key set to a boolean is rejected by the schema at that key.

**What I checked**

- The parsed render matches the base commit's for the default values, `-f resource-profiles/dev.yaml`, `-f resource-profiles/prod.yaml`, and the M2M plus policy-admin branch. The only exception is a Secret token that is randomly generated on each render.
- The text render differs only in quote style (`'350m'` became `"350m"`). One value does change type: a number passed in, such as `--set-json CPU_LIMIT=2`, now renders as `2` instead of `"2"`. Kubernetes reads both as the same amount.
- `helm lint` passes with the prod profile.
- The skill's chart checker reports nothing new. Its findings drop from 108 to 104: the four removed are the old quoted lines.

**Release note to include** (this is a breaking change)

> The authz-agent container's sizing keys took the platform's resource-profile names: `AUTHZ_AGENT_CPU_REQUEST` → `CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT` → `CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` → `MEMORY_REQUEST`, `AUTHZ_AGENT_MEM_LIMIT` → `MEMORY_LIMIT`. A values file that still sets an old key fails the render and names its replacement; rename the keys in your own profiles. If you upgrade with `--reuse-values`, use `--reset-then-reuse-values`, or pass your corrected values files with `--reset-values`. With `--reuse-values`, the previous chart's defaults still carry the old keys, so every install fails the guard, even one that never set them.

**Proposed, not done**

1. **Check whether Cloud-Deployer already passes `CPU_REQUEST` and the other three keys to every service.** If it does, installs that never set the agent's sizing will change size on upgrade, from the chart's defaults to the platform profile's numbers, with no error. I couldn't check this from the repository. If it's true, the release note should say so.
2. **Rename `AUTHZ_POLICY_ADMIN_*` to fit the platform profiles too?** I left those keys alone. The platform keys can only size one container, and the agent is the one they now size.
3. **Fix the 104 checker findings already on the base commit, in a separate change.** They include the hand-written quotes on the two `ephemeral-storage` lines next to the lines I changed. I left them because the task said not to touch those keys.
