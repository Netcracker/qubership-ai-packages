The four agent resource keys now use the platform's names, and an upgrade that still carries the old ones fails with a clear error. I haven't committed anything.

**Message for the reviewer**

**What changed**
- I renamed `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The values are unchanged.
- The rename touches `values.yaml`, `values.schema.json`, `templates/deployment.yaml`, `resource-profiles/dev.yaml` and `resource-profiles/prod.yaml`.
- The ephemeral-storage keys, `AUTHZ_DECISION_LOG_SIZE_LIMIT` and the HPA keys are untouched.

**Upgrade behaviour**
- The schema allows extra properties, so a values file or profile that still has the old keys would render without any warning. The Pod would silently fall back to the chart defaults. For a copy of the old prod profile that means 13Gi of memory and a 15-CPU limit dropping to 700Mi and 400m.
- I added a check in `authz-agent.validateValues` in `templates/_helpers.tpl`. If any old key is set, the render fails and lists each old key with its new name. This follows the existing check for the keys removed in ADR-0080.
- I also updated the existing ADR-0080 error message, which pointed at the old names.

**Checks**
- A plain render works.
- The prod profile renders requests of 7500m and 3584Mi and limits of 15 and 13Gi.
- Setting `AUTHZ_AGENT_MEM_LIMIT` and `AUTHZ_AGENT_CPU_LIMIT` fails with `AUTHZ_AGENT_CPU_LIMIT -> CPU_LIMIT, AUTHZ_AGENT_MEM_LIMIT -> MEMORY_LIMIT`.
- `test/scripts/test-chart-render.sh` passes.
- I did not add a render test for the new failure case.

**Proposed, not done**
- **Fall back to the old keys:** if failing the upgrade is too disruptive, the template could use the old key when it is set. That keeps old profiles working but keeps the old names alive, so I chose the loud failure. It needs a decision.
- **Release notes:** this breaks installs that carry old profiles, so it needs a release-note or migration entry. I found no changelog in the repo.
- **Policy-admin keys:** `AUTHZ_POLICY_ADMIN_{CPU,MEM}_{REQUEST,LIMIT}` still use the old naming. They are a separate container, and I only changed the agent's keys, so I left them. Aligning them is a one-line pattern if you want it.
- **Bare names:** `CPU_REQUEST` and the others are now unprefixed. If the policy-admin container ever follows the platform names too, the two would collide. I'd settle that before doing it.
