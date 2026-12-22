I renamed the four keys. An installation that upgrades with an old resource profile now has its upgrade stopped, with a message naming each new key, rather than quietly losing its sizing. `test/scripts/test-chart-render.sh` passes, and `helm lint` with the prod profile is clean. Nothing is committed.

**Message for the reviewer**

> **Rename the agent's CPU and memory keys to the platform resource-profile names**
>
> The chart sized the agent with `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT`. Resource profiles written for the platform use `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`, so they did nothing to this chart. The four keys now use the platform names in `values.yaml`, `values.schema.json`, `templates/deployment.yaml`, and both `resource-profiles/dev.yaml` and `resource-profiles/prod.yaml`. The numbers have not changed.
>
> The ephemeral-storage keys, `AUTHZ_DECISION_LOG_SIZE_LIMIT`, the `HPA_*` keys and the `AUTHZ_POLICY_ADMIN_*` sizing are unchanged.
>
> **What happens to installations on their own copies of the old profiles.** The schema allows unknown keys (`additionalProperties: true`). Without a guard, the old keys would be silently ignored and the Pod would fall back to the chart defaults. A prod install would go from a 13Gi memory limit to 700Mi, and from 15 CPUs to 400m, in a single upgrade.
>
> To prevent that, `authz-agent.validateValues` in `_helpers.tpl` now fails the render if any of the old names is still set. The error names each replacement (`AUTHZ_AGENT_MEM_LIMIT -> MEMORY_LIMIT`, …). This follows the guard that already handles the pre-ADR-0080 per-container keys. An upgrade with an old profile therefore stops before anything changes; it never runs with the wrong sizing. The fix is to rename the four keys in that profile and keep the numbers. I checked this by rendering the old prod profile from `HEAD`, which fails with that message.
>
> The ADR-0080 guard's message used to point at the `AUTHZ_AGENT_*` names. It now points at the new ones, so someone coming from the five-container chart isn't sent to keys that are themselves rejected.
>
> **Tests** (`test/scripts/test-chart-render.sh`):
> - The four platform keys reach the container's resources. They are tested with values nothing else sets.
> - The shipped dev and prod profiles both render.
> - Each old key is rejected, and the error names its replacement.
>
> **Things to know before merging:**
> - **Platform-wide keys now apply.** Any `CPU_REQUEST` / `CPU_LIMIT` / `MEMORY_REQUEST` / `MEMORY_LIMIT` that the deployer already passes to every service now sizes the agent; before, the chart ignored it. That is the point of the change, but the first upgrade in an environment with such a profile will resize the agent to the platform's numbers.
> - **Old profiles block upgrades until edited.** Installations that pass an old profile copy will fail to upgrade until someone renames the keys. Release notes should say so.
>
> **Proposed, not done:**
> 1. **Accepting the old names as fallbacks instead of failing**, which would make upgrades smoother. The catch: Helm can't tell a default from a value someone set. This would mean taking the four defaults out of `values.yaml` and putting them in the template, and deciding which name wins when both are set (an old profile plus platform keys). I chose the explicit failure to match the ADR-0080 precedent; this is worth doing only if blocked upgrades are not acceptable.
> 2. **Removing the old-name guard later.** It can go once no installation carries the old names. It should get the same deprecation window as the ADR-0080 one.
> 3. **Renaming the ephemeral-storage keys too.** These still use the `AUTHZ_AGENT_` prefix, which was out of scope here. If the platform has a name for them, renaming them under the same guard would finish the alignment.
