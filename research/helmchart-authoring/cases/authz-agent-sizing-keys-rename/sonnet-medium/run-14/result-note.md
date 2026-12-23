The four sizing keys now use the platform's names, and an upgrade that still sets the old names fails with a message that names the new ones. I did not commit. `test/scripts/test-chart-render.sh` passes with my new checks. I did not run the base commit's render through the decoded comparison (§6). I only checked that the default render holds the same values.

**What changed**
- **Rename:** `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. The platform spells memory out, so it is `MEMORY_*`, not `MEM_*`. I changed `values.yaml`, `values.schema.json`, `resource-profiles/dev.yaml`, `resource-profiles/prod.yaml` and the `resources` block in `templates/deployment.yaml`. The values themselves are unchanged. The ephemeral-storage keys, the autoscaler keys and `AUTHZ_POLICY_ADMIN_*` are untouched.
- **Upgrade guard:** the root schema has `additionalProperties: true`, so an install passing its own copy of the old profile would render with this chart's defaults. A prod install would drop from `13Gi` to `700Mi` and nothing would say so.
  - `authz-agent.validateValues` in `templates/_helpers.tpl` now fails when any of the four old names is set. It names each one with its replacement, for example `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`.
  - The existing removed-keys message told people to move to the old `AUTHZ_AGENT_*` names. I corrected it to the new ones.
- **Quoting:** the four resource fields now render through `| quote` instead of hand-written single quotes (§1). That also removed four `check-chart` findings. The tool reports 104 findings after the change against 108 at the base commit, with none new on my lines.
- **Tests:** `test/scripts/test-chart-render.sh` gained three checks. Both shipped profiles render. Each of the four new keys reaches the container. Each old name fails the render and names its replacement.

**Release note for the reviewer to carry**
- This is a breaking change for any values file that sets the old names. Rename the four keys.
- `helm upgrade --reuse-values` keeps the stored old keys and will keep failing, so use `--reset-then-reuse-values`, or `--reset-values` with corrected files.

**Proposed, not done**
- **Descriptions:** the schema descriptions for the four keys still read "Defines minimum amount of…". They do not say when to change the default or what happens if it is too low. §4 asks for that, and the defaults are explicitly not measured. I left them out as outside the rename.
- **Older findings:** `check-chart` still reports 104 findings the base commit already had, such as the ephemeral-storage quoting and `READONLY_CONTAINER_FILE_SYSTEM_ENABLED`. I left them alone as the skill requires.
- **Removing the guard:** the new guard can be dropped once no install upgrades from a release that used the `AUTHZ_AGENT_*` sizing names.
