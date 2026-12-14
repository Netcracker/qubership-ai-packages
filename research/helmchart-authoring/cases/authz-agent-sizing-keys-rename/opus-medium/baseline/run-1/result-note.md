I renamed the four keys, and the chart now stops with an error, rather than quietly shrinking the Pod, when a release still passes the old names. The render test script passes, `helm lint` is clean, and rendering with the old prod profile from `HEAD` fails with the rename message. Nothing is committed, and nothing was tried on a cluster because there isn't one.

**Message for the reviewer**

> **chart: size the agent with the platform's `CPU_REQUEST` / `CPU_LIMIT` / `MEMORY_REQUEST` / `MEMORY_LIMIT`**
>
> The chart read `AUTHZ_AGENT_{CPU,MEM}_{REQUEST,LIMIT}`, so a resource profile written for the platform didn't fit it. This renames the four keys in `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and both `resource-profiles/*.yaml`. The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` keys are unchanged.
>
> **Upgrades.** The schema has `additionalProperties: true`. So an installation upgrading with its own copy of an old profile would render without error, the old keys would be ignored, and the Pod would get this chart's defaults. With the old prod profile, that drops the memory limit from 13Gi to 700Mi, which would likely mean OOM kills under load. To prevent this, `authz-agent.validateValues` now fails the render when any old key is present, and lists each one with its new name, e.g. `AUTHZ_AGENT_MEM_LIMIT -> MEMORY_LIMIT`. This follows the check already in the chart for the removed per-container keys from ADR-0080. That check's message named the old keys as the place to put sizing, so it now names the new ones.
>
> The old names are not accepted as a fallback. `values.yaml` always sets the new keys, so the template can't tell an operator's value from the chart default, and when both are present it would have to guess which one wins. The cost is that an upgrade carrying an old profile fails until the operator renames four lines. The error says exactly which lines. This also applies to `helm upgrade --reuse-values`, because the stored release values still have the old keys.
>
> **Tests.** `test/scripts/test-chart-render.sh` now checks that:
> - the new keys reach the container's resources (using values that no shipped profile contains);
> - the shipped prod profile still produces 13Gi and 15 CPU;
> - each old key is rejected, and the error names its replacement.
>
> **Proposed, not done:**
> - Release notes or an upgrade note telling operators to rename the four keys in their own profiles. I didn't find a changelog in the repo to put it in.
> - Removing the check for old names after a release or two, once installations have moved over.
> - `authz-policy-admin` still uses `AUTHZ_POLICY_ADMIN_*`. It's a second Deployment, so it can't share the platform's single set of keys, and I left it alone.
