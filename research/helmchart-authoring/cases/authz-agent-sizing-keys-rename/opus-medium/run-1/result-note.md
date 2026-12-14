I renamed the four keys to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. An install that upgrades with an old profile still setting `AUTHZ_AGENT_*` now fails the render with a message naming the new key. Without that check, it would silently drop to the chart's defaults: the old prod profile would go from a 13Gi memory limit to 700Mi. The render tests pass, including the new ones, and `helm lint` with `test/k8s/values.yaml` passes. Nothing is committed.

**Message for the reviewer**

**What changed and why**

- **Rename.** The chart now takes the four platform names, so a platform resource profile fits the agent container as it fits any other service. The rename is applied in `templates/deployment.yaml`, `values.yaml` (same default numbers, plus a comment giving the old names), `values.schema.json` (properties renamed; each description names the key it replaces), and both shipped profiles, `resource-profiles/dev.yaml` and `prod.yaml`. The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` sizing are unchanged.
- **Old keys fail the render.** The schema accepts keys it doesn't list, because the platform adds its own, so on their own the old names would be accepted and ignored. A new check in `authz-agent.validateValues` (`templates/_helpers.tpl`) fails the render for each old key that is set, giving the old and new name, e.g. `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`.
- **Existing message corrected.** The earlier error for the five-container keys (`ENVOY_*`, `OPA_*`, …) told operators to use the `AUTHZ_AGENT_*` names, which would now fail. It names the new keys instead.
- **Rendering.** The four lines now render through `toJson` instead of being pasted between quotes. A whole CPU count such as `2` stays a number, and a value containing a quote no longer breaks the YAML. For the default values and both shipped profiles, the rendered output is identical to the base commit's. The only difference is the opa-auth Secret's random token, which changes on every render anyway.
- **Tests** (`test/scripts/test-chart-render.sh`):
  - each shipped profile renders and its four values reach the container unchanged;
  - values set with `--set-json` arrive with the right type;
  - each old key fails with the expected message;
  - the five-container check names the new keys.

  I checked that the tests catch mistakes: removing the new check, pointing the template back at an old key, or switching to `quote` each makes a test fail. The script now needs `yq`, which `ubuntu-latest` runners already include.
- **Checker.** The skill's `check-chart.mjs` reports four fewer problems than on the base commit and no new ones.

**Upgrade impact (for the release note)**

- An install whose own values set any `AUTHZ_AGENT_{CPU,MEM}_*` key fails to upgrade until it renames them.
- `helm upgrade --reuse-values` fails for every install, including ones that never set the keys, because it keeps the old chart's defaults, which contain the old names. Pass the values files again or use `--reset-then-reuse-values`; the error message says so.
- If the deployer already passes the platform's `CPU_REQUEST` and the other three keys to every chart, an install that relied on this chart's defaults will be sized by the platform profile after upgrading. That is the point of the change, but it changes what those installs get without any error.

**Proposed, not done**

- The two ephemeral-storage lines in `deployment.yaml` use the same pasted-between-quotes pattern and could use `toJson`. I left them, as asked.
- The checker reports about 100 similar problems on lines this change doesn't touch, in `_helpers.tpl`, `deployment.yaml`, `authz-policy-admin.yaml`, `mesh-routes.yaml`, the HPA template and others. Those deserve their own issue.
- `AUTHZ_POLICY_ADMIN_{CPU,MEM}_*` still don't follow the platform convention. A per-container naming scheme may be worth deciding before anyone renames them.
