I renamed the four keys and made old values files fail loudly, so an upgrade can't silently shrink the Pod. Nothing is committed. `test/scripts/test-chart-render.sh` passes, and `helm lint` passes with the default values and with the prod profile. I deleted the new guard and broke a template line on purpose; the new tests failed both times.

**Message for the reviewer**

> **chart(authz-agent): size the agent with the platform's `CPU_REQUEST`/`CPU_LIMIT`/`MEMORY_REQUEST`/`MEMORY_LIMIT`**
>
> **What changed**
> - **Key names:** `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. This covers `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and both shipped `resource-profiles/`. A platform resource profile now applies to this chart as written. The ephemeral-storage, autoscaler and `AUTHZ_POLICY_ADMIN_*` keys are unchanged.
> - **Old names now fail the render.** The schema's root accepts unknown keys, so an install's own copy of the old prod profile would otherwise render without any error and get the dev-sized defaults: the memory limit would drop from 13Gi to 700Mi on upgrade. A new check in `authz-agent.validateValues` (`_helpers.tpl`) fails on any old name that is set, naming it and its replacement, e.g. `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`. The existing error message for the ADR-0080 keys used to point operators at the old names; it now names the new ones.
> - **Template lines:** the four lines now render through `| quote` instead of hand-written single quotes. For every value in use the output is the same.
> - **Docs:** the comment in `values.yaml` and the schema descriptions now give the new names, the old ones, and what goes wrong when a value is too small (CPU throttling, OOMKilled restarts, eviction).
> - **Tests** in `test/scripts/test-chart-render.sh`, with renders parsed by Helm's own YAML reader:
>   - each new key reaches the agent container;
>   - an unquoted number renders as written;
>   - the dev and prod profiles render and size the container as written;
>   - each of the four old keys fails the render with a message naming its replacement.
>
> **Checked:** the parsed render matches the base commit's for the default values, the dev profile, the prod profile, and the prod profile with policy-admin and the autoscaler enabled. The only difference is a randomly generated Secret token, which differs between two renders of the base commit too. The chart checker (`check-chart.mjs`) reports nothing new compared with the base commit.
>
> **Breaking change — release note**
> - **Own values files:** installs that set the old names must rename them to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. Until they do, the upgrade fails and the error names each key to rename.
> - **`helm upgrade --reuse-values`:** this fails for *every* install, including ones that never set these keys, because the previous chart's defaults carry the old names. Upgrade with `--reset-then-reuse-values` instead, or with `--reset-values` plus your corrected values files.
>
> **Proposed, not done**
> 1. **Missing test for the older check.** The ADR-0080 check for the removed per-container keys (`ENVOY_*`, `OPA_*` and so on) has no render test; it should get one like the four added here.
> 2. **Older checker findings left alone.** The checker still flags hand-quoted values on lines this change didn't touch, including the ephemeral-storage lines right next to the renamed ones (`deployment.yaml:211,215`) and the `AUTHZ_POLICY_ADMIN_*` resources. These need a separate change.
> 3. **Empty or null values aren't rejected.** An empty or null sizing value still produces an empty or null quantity in the manifest, same as before. Whether to add a `required` depends on whether platform profiles ever leave a limit empty on purpose, so I didn't change it.
> 4. **`AUTHZ_POLICY_ADMIN_*` keys keep their names.** If the platform sizes that stub's Deployment through its own profile too, it needs its own naming decision.
> 5. **The ADR still uses the old names.** `docs/decisions/…-adr-0080-…md` refers to `AUTHZ_AGENT_*`; I left the historical record as written. A follow-up note or ADR could record the rename.
