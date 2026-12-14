**Reviewer note**

**What changed**
- I renamed the four sizing keys to the platform's names: `AUTHZ_AGENT_CPU_REQUEST` and `AUTHZ_AGENT_CPU_LIMIT` became `CPU_REQUEST` and `CPU_LIMIT`. `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` became `MEMORY_REQUEST` and `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json` (the property, its `$id` and its title), both resource profiles, and `templates/deployment.yaml`. The values are unchanged.
- On the lines I touched in `deployment.yaml`, the four resource values now render through `| quote` instead of hand-written `'{{ }}'` quotes.
- I left the ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` keys alone.

**Upgrade handling**
- The root schema has `additionalProperties: true`. A values file that still sets `AUTHZ_AGENT_MEM_LIMIT: 13Gi` would therefore render without any error. The Pod would drop to the chart default of 700Mi and a prod install would be throttled.
- To stop that, I added the four old names to the removed-keys list in `authz-agent.validateValues` in `_helpers.tpl`. A values file that still sets one of them now fails the render, and the message names the old key and the new keys.
- I changed the existing message and comment, which pointed at the `AUTHZ_AGENT_*` names, so they now point at the new names.

**Tests**
- `test/scripts/test-chart-render.sh` gained three checks:
  - Each old key must fail the render with the guard's message.
  - The new keys must reach the container's requests and limits.
  - The dev and prod profiles must still render.
- The whole script passes, including the existing checks, and `helm template` renders with the defaults.
- I did not run the check that deleting the guard makes the new tests fail.
- The `check-chart.mjs` script reports 108 findings after my change, down from 112 before it, and none of them are on lines I wrote. The rest were already there and I left them.

**Release note (breaking change)**
- Anyone upgrading with their own copy of the old resource profile must rename the four keys. Otherwise the render fails and names them.
- `--reuse-values` keeps the old keys and fails every upgrade, including installs that never set them. Use `--reset-then-reuse-values`, or `--reset-values` with corrected values files.

**Proposed, not done**
- Several existing checks fail in `_helpers.tpl` and the other templates: `quoted-interpolation` and `printf-verb`. They are a separate change.
- The new test for each old key only checks that the message names the new key. The message always lists all the new names, so a wrong mapping would not be caught. A stricter assertion would need a per-key message.
- Nothing is committed.
