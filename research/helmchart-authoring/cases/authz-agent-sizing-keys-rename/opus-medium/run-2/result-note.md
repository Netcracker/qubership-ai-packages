The authz-agent chart now takes `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`, so a platform resource profile sizes it. An install that still sets one of the four old names now fails the render with a message naming the new key. `test/scripts/test-chart-render.sh` passes with the new tests, and nothing is committed.

## Message for the reviewer

**What changed**

- **Rename.** The four CPU and memory keys took the platform's names in `values.yaml`, both resource profiles (`dev.yaml`, `prod.yaml`), `values.schema.json` and the agent container's `resources` in `templates/deployment.yaml`. The ephemeral-storage keys, the autoscaler keys and the policy-admin keys are unchanged.
- **Old names fail the render.** The root of the schema accepts unknown keys, so without a guard an install upgrading with its own copy of the old prod profile would render with no error and get the dev-sized defaults. Its memory limit would drop from 13Gi to 700Mi. A new check in `authz-agent.validateValues` (`_helpers.tpl`) fails when any old name is set, and the message gives each old name with its new one. The existing guard for the ADR-0080 keys now points at the new names in its message.
- **The four keys are required in the schema.** The Deployment can't be built without them. Setting one to `null` now fails the render naming the key; before, it would have reached the API server as an empty quantity.
- **The four template lines render through `| quote`** instead of hand-written single quotes. Nothing an install gets changes: the parsed render matched the base commit for the default values, both profiles, integer, large-integer and fractional values, and the HPA, policy-admin and Kubernetes-M2M toggles. The generated Secret token is random on every render, so I left it out of the comparison. These lines were also checker findings; the chart's checker now reports 4 fewer findings and no new ones.
- **Text.** The `values.yaml` comment and the schema descriptions name the old keys and say what goes wrong when a value is too low or too high.
- **Tests added to `test/scripts/test-chart-render.sh`** (the script now also needs `yq`):
  - Each new key reaches the agent container exactly as set, including text with quotes, a backslash, `: ` and ` #`.
  - Both shipped profiles render and size the container with their own numbers.
  - Setting each key to `null` fails the render naming it.
  - Each old key fails with the rename message naming its replacement. This one runs with `--skip-schema-validation`, so the template guard is the only check.

**Upgrade impact, for the release note.** This is a breaking change for any install whose values files set `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` or `AUTHZ_AGENT_MEM_LIMIT`. The fix is to rename them as above. Installs upgrading with `helm upgrade --reuse-values` will fail even if they never set these keys, because Helm keeps the old chart's defaults, which include the old names. Those installs need `--reset-then-reuse-values`, or to pass their values files again. The error message says this too.

**Proposed, not done**

- The four ephemeral-storage lines in `deployment.yaml` still use hand-written quotes, and the checker reports about 100 other findings of that kind across the chart. I left them because you asked me not to touch the ephemeral-storage keys and they were out of scope. They are worth a separate change.
- Check whether the deployer already injects `CPU_REQUEST` and the other three into every chart from the platform profile. If it does, an install with no explicit override will now pick up the platform's sizing instead of this chart's dev defaults. That is the goal of the change, but it is a sizing change to expect on the first upgrade.
- I did not decide whether the policy-admin sizing keys (`AUTHZ_POLICY_ADMIN_*`) should follow the platform names too. That is a separate component with its own sizing.
