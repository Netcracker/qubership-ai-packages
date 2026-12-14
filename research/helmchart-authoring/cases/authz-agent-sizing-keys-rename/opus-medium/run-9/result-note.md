I renamed the four keys. Any values file that still sets an old name now fails the render, and the message names the key and its new name. Nothing is committed. `test/scripts/test-chart-render.sh` passes (55 checks) and `helm lint` is clean.

**Message for the reviewer**

> **chart: size the authz-agent container with the platform's resource-profile keys**
>
> The platform's resource profiles size every service with `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. This chart took `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT`, so a platform profile set keys the chart never read. This change renames the four keys to the platform's names in `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and both `resource-profiles/*.yaml`. The ephemeral-storage keys, the HPA keys and the `AUTHZ_POLICY_ADMIN_*` keys are unchanged. The `values.yaml` comment and the schema descriptions now say that these keys size only the authz-agent container, and that authz-policy-admin keeps its own keys.
>
> **Installations that upgrade with their own copies of the old profiles.** The root schema allows any key (`additionalProperties: true`), so an old name would render with no error and the container would quietly fall back to the chart defaults. With the old prod profile that means the memory limit drops from 13Gi to 700Mi. `authz-agent.validateValues` in `templates/_helpers.tpl` now fails the render when any old name is set. The message lists each one with its new name, for example `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`. The existing ADR-0080 guard message, which pointed users at the old names, now points at the new ones.
>
> **Breaking change, which needs a release note.** Anyone who sets the old names in their own values files has to rename them. Upgrading with `--reuse-values` fails for *every* install, including installs that never set these keys. That is because `--reuse-values` keeps the previous chart's defaults, and those still contain the old names. Such installs should upgrade with `--reset-then-reuse-values`. Installs that set the old names themselves should pass their corrected values files with `--reset-values`. The guard's message says the same.
>
> **Rendering.** The four lines now render through `| toJson` instead of hand-written quotes. The decoded render, parsed with Helm's own YAML reader, is identical to the base commit's for the default values, `dev.yaml` and `prod.yaml`. The chart checker (`check-chart.mjs`) reports no new findings, and four fewer than before.
>
> **Tests** (`test/scripts/test-chart-render.sh`):
> - Setting the four new keys changes the container's `resources` in the decoded render.
> - `dev.yaml` and `prod.yaml` each render with the numbers they state.
> - Setting each old name fails, and the test checks the guard's own message.
>
> I made two deliberate breakages to check the tests: reading an old name in the template fails three tests, and leaving one old name out of the guard fails its test.
>
> **Proposed, not done:**
> 1. Write the release note above. The repository has no CHANGELOG, so it belongs in the PR description and the release notes.
> 2. The two ephemeral-storage lines next to the changed ones still use hand-written quotes (`deployment.yaml:211,215`), and the checker reports them. I left them alone because those keys were out of scope; switching them to `| toJson` would be a small follow-up.
> 3. The checker still reports about 100 older findings across the chart, mostly the same quoting problem and some `printf "%s"` uses. They deserve an issue rather than being fixed here.
> 4. Consider closing the root schema, or at least listing every removed key in one guard. Today any misspelt or outdated key is still accepted with no error.
