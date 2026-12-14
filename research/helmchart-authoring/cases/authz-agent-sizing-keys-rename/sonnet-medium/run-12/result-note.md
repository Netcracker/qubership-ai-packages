Nothing is committed. The render test script passes, `helm lint` is clean, and `check-chart.mjs` has no finding on the resource lines.

**Reviewer note**

**What changed**
- `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The rename covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and `templates/deployment.yaml`. The default and profile values are unchanged.
- The ephemeral-storage keys, the autoscaler keys and the `AUTHZ_POLICY_ADMIN_*` keys are untouched.
- In `templates/deployment.yaml`, the four resource lines now render with `| toJson` instead of hand-written quotes. The rendered values are the same for the defaults and both profiles. A numeric value such as `CPU_LIMIT=2` now renders as `2`, not `'2'`.

**Why the old names fail the render**
- The schema root has `additionalProperties: true`, so it can't reject the old names. An install that upgrades with its own copy of an old profile would render with no error, and the Pod would silently fall back to the chart defaults (`700Mi` memory limit, `400m` CPU limit).
- I added a guard to `authz-agent.validateValues` in `templates/_helpers.tpl`. It fails the render if any of the four old keys is set, and the message names the old key and its replacement.
- The existing "removed per-container keys" message pointed at the old names, so I updated it to the new ones.

**Tests**
- `test/scripts/test-chart-render.sh` now has a test for each of the four old keys. Each one sets the old key with `--skip-schema-validation` and expects the guard's own message.
- It also renders `dev.yaml` and `prod.yaml` and checks that the CPU limit and memory request reach the Deployment.

**Upgrade impact (needs a release note)**
- This is a breaking change to the values. An install that sets any of the four old keys now fails on upgrade until it renames them.
- Operators must rename the keys in their own values files and profiles.
- `--reuse-values` keeps the old keys, so it fails too. They should use `--reset-then-reuse-values`, or pass corrected files with `--reset-values`.
- I did not write the release note.

**Proposed, not done**
- A cleaner migration would accept the old names as deprecated aliases for a release. I chose to fail because the skill prefers failure over a silent change of meaning. Say if you want the alias instead.
- `check-chart.mjs` reports 100 existing findings (for example `quoted-interpolation` in `secret.yaml` and `service.yaml`). I left them alone because they're outside this change.
- The schema descriptions and `values.yaml` comments for the four keys don't say when to raise them or what happens if they're set too low. That is a gap against §4 and I didn't fill it. Say so if you want it included.
