I renamed the four keys and made old values files fail the upgrade instead of silently losing their sizing. `test/scripts/test-chart-render.sh` passes, and nothing is committed.

## What changed

- **Rename.** `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. This covers `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and both shipped profiles (`resource-profiles/dev.yaml`, `prod.yaml`). The default numbers are unchanged. The schema descriptions now name the old key each one replaces, and `values.yaml` has a comment saying the same.
- **Old profiles fail the upgrade on purpose.** The schema accepts any top-level key, so without a check an install upgrading with its own copy of the old prod profile would render cleanly and fall back to the chart's defaults. Its memory limit would drop from 13Gi to 700Mi with no warning.
  - A new check in `authz-agent.validateValues` (`templates/_helpers.tpl`) fails the render when any old key is set. The error names each one with its replacement, for example `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`.
  - Setting an old key to `null` doesn't trip the check. That's how a values file layered on top clears a key an earlier file set.
  - The existing check for the five-container keys (`ENVOY_*`, `OPA_*`, …) told operators to move to the `AUTHZ_AGENT_*` names. It now points to the new names.
- **Rendering.** The four lines I rewrote use `| toJson` instead of hand-written quotes, which is the right form for Kubernetes fields that take a number or a string. For the default install and both profiles, the parsed render is the same as before the change. The only difference is a randomly generated Secret token, which differs on every render anyway.
- **Tests added to `test/scripts/test-chart-render.sh`.** They read the rendered output with Helm's own YAML parser:
  - The default render, non-default values (including a number), and the dev and prod profiles each set the agent's cpu and memory as expected.
  - Each old key fails the render and the error names its replacement. These run with schema validation off, so the check itself is what's being tested.
  - An old key set to `null` still renders.
  - The five-container check's error now names `MEMORY_LIMIT`.

  To confirm the tests catch real bugs, I disabled the new check and then swapped two keys in the deployment. Each break caused 4 test failures.

## Release note needed (breaking change)

- Any values file or deployment parameter that still sets one of the four old keys now fails the upgrade. Move each value to its new key and remove the old one.
- **`helm upgrade --reuse-values` will fail for every install, even ones that never set these keys.** The previous chart's own defaults included the old keys, and `--reuse-values` carries them forward. Use `--reset-then-reuse-values`. Installs that did set the old keys should pass their corrected values files with `--reset-values`.

## Proposed, not done

- **Possible clash with platform-wide values.** The new names are generic. If the deployer passes one platform-wide `CPU_REQUEST`/`MEMORY_LIMIT` into every chart, those values will now size this agent. That's the intent, but someone should confirm the platform doesn't inject a shared value meant for a different service. The policy-admin Deployment keeps its own `AUTHZ_POLICY_ADMIN_*` keys.
- **Null behaviour changed slightly.** Setting a new key to `null` now leaves that request or limit out of the Pod spec, so Kubernetes applies its own default. Before, the chart rendered `''`, which the API server rejects. If an unset value should fail the render instead, the template needs a `required` check.
- **Existing issues I left alone.** The ephemeral-storage lines next to the ones I changed are still hand-quoted. You asked me to leave those keys alone, and the issue predates this change. The chart-checking script that ships with the skill still reports 104 such issues elsewhere in the chart (down from 108; the 4 fixed are the lines I rewrote). They should go in an issue rather than this change.
