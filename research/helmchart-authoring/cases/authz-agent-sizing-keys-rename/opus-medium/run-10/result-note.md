The four keys are renamed. If an install's own values file still sets any of the old keys, the render now fails and names the new key to use. Otherwise that install would quietly drop to the chart's defaults. `test/scripts/test-chart-render.sh` passes, and nothing is committed.

**Message for the reviewer**

> **chart: take the platform's names for the agent's CPU and memory keys**
>
> The platform's resource profiles size every service with `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. This chart read `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` instead, so a platform profile had no effect on the agent. The chart now reads the platform's names.
>
> What changed:
> - `values.yaml`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `values.schema.json` use the new names. The sizes are the same. Each schema description says which old key the new one replaces.
> - `deployment.yaml` renders the four values with `| toJson` instead of putting them between hand-written quotes. With the default values and with each shipped profile, the parsed render is the same as before.
> - **Old keys fail the render.** The schema accepts unknown keys, so without a check a values file with the old names would render with the chart's defaults. A copy of the old prod profile would drop from a 13Gi memory limit to 700Mi. A new check in `authz-agent.validateValues` lists each old key that is still set, with its value and its new name, for example `AUTHZ_AGENT_MEM_LIMIT (set to "13Gi") is now MEMORY_LIMIT`.
> - The old keys cannot simply keep working as fallbacks. `values.yaml` always sets the new keys, so the chart cannot tell whether a new key was set by the operator or is just the default.
> - The existing error about the old five-container keys (ADR-0080) now points to the new names.
> - `test-chart-render.sh` adds three checks:
>   - both shipped profiles render, and their four values reach the agent container;
>   - a values file with only the four platform keys sizes the container;
>   - each old key fails the render with its new name in the message. Deleting the new check makes these four tests fail.
>
> **Release note (proposed, not written).** Upgrading is a breaking change in two ways:
> 1. **Old keys stop the upgrade.** A values file or profile copy that sets any `AUTHZ_AGENT_{CPU,MEM}_{REQUEST,LIMIT}` key fails until it is renamed. Upgrades with `--reuse-values` fail for every install, because the old chart's defaults contain the old keys. Use `--reset-then-reuse-values`, or `--reset-values` with corrected files.
> 2. **Platform values now apply.** If the deployer already passes the platform's `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT` to every service, those values used to be ignored here and now size the agent. That size can be smaller than the 700Mi / 13Gi limits the agent had before. The chart cannot detect this. Before rolling out, compare the platform profile's numbers for this service with the agent's current sizing.
>
> **Proposed, not done:**
> - The checker found 108 problems before this change and 104 after; only the four lines this change rewrote were fixed. The rest were already there and are left for a separate change. These include the two ephemeral-storage lines right next to the edited ones, which still use hand-written quotes (kept as you asked), and the `AUTHZ_POLICY_ADMIN_*` resource lines.
> - The `AUTHZ_POLICY_ADMIN_*` sizing keys and the autoscaler keys keep their names, as asked.

Files changed:
- `helm-templates/authz-agent/values.yaml`
- `helm-templates/authz-agent/values.schema.json`
- `helm-templates/authz-agent/resource-profiles/dev.yaml`
- `helm-templates/authz-agent/resource-profiles/prod.yaml`
- `helm-templates/authz-agent/templates/deployment.yaml`
- `helm-templates/authz-agent/templates/_helpers.tpl`
- `test/scripts/test-chart-render.sh`
