**Reviewer note**

**What changed**
- I renamed the agent's four sizing keys to the platform's names:
  - `AUTHZ_AGENT_CPU_REQUEST` is now `CPU_REQUEST`.
  - `AUTHZ_AGENT_CPU_LIMIT` is now `CPU_LIMIT`.
  - `AUTHZ_AGENT_MEM_REQUEST` is now `MEMORY_REQUEST`.
  - `AUTHZ_AGENT_MEM_LIMIT` is now `MEMORY_LIMIT`.
- The rename covers `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml` and `prod.yaml`, and the agent container's `resources` block in `templates/deployment.yaml`. Defaults and profile numbers are unchanged.
- The ephemeral-storage keys, the autoscaler keys, and the `AUTHZ_POLICY_ADMIN_*` sizing keys are untouched.
- On those four lines I replaced the hand-written `'{{ … }}'` quoting with `| toJson`, per §1 of the skill. Existing values still render the same way, for example `"7500m"` and `"15"`. A numeric value now renders as a number instead of an exponent-form string.
- The four schema descriptions and the `values.yaml` comment now say when to raise each value and what goes wrong if it's too low: CPU throttling, or an OOMKill.

**Old values files**
- The chart's root schema is `additionalProperties: true`, so I can't close it. An install that still passes its own copy of the old profile would have rendered cleanly with the new defaults of 400m CPU and 700Mi memory. For a prod install that is a drop from 15 CPU and 13Gi.
- I added the four old names to the existing removed-keys guard in `authz-agent.validateValues`. A values file that still sets any of them now fails the render and names the key. The message lists the replacements.
- I also corrected the guard's comment, which said 8Gi where the old prod limit was 13Gi.

**Verification**
- I added render checks to `test/scripts/test-chart-render.sh`:
  - Each new key reaches the container.
  - Each old key fails the render naming itself.
  - Both shipped profiles render.
- The script passes. `check-chart.mjs` reports 108 findings against 112 on the base, with none new.
- I did not run the decoded comparison against the base commit that §6 describes. The default and prod renders look the same by eye.

**Release note needed (breaking)**
- The upgrade steps differ by how the install passes its values:
  - **Own values files that set the old keys:** rename them to the new keys.
  - **`--reuse-values`:** this fails for every install, even ones that never set the keys, because the old chart's defaults carry the old names. Use `--reset-then-reuse-values`, or `--reset-values` with corrected files.

**Proposed, not done**
- **Policy-admin keys:** `AUTHZ_POLICY_ADMIN_{CPU,MEM}_*` still use the old naming. You asked for four keys only, so I left them. They could get the same treatment.
- **Other ADR-0080 keys:** the guard also lists the old per-container keys such as `ENVOY_CPU_REQUEST`. Their message now points to the new names.
- **Scope of `check-chart.mjs`:** the 108 remaining findings predate this change and I left them alone.

I haven't committed anything.
