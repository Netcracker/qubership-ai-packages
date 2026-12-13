I renamed the four keys to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. A values file that still sets one of the old keys now fails the render and names the new key. `test/scripts/test-chart-render.sh` passes with 64 checks, `helm lint` is clean, and nothing is committed.

**Message for the reviewer**

**What changed and why.** The agent's CPU and memory keys now use the platform's names, so a platform resource profile sizes authz-agent like every other service.

- **Values, profiles, schema:** `values.yaml`, `resource-profiles/dev.yaml` and `resource-profiles/prod.yaml` use the new names, with the same numbers as before. The four schema entries are renamed and their descriptions now say what a wrong value looks like (Pending with FailedScheduling, CPU throttling, OOMKilled). I left the ephemeral-storage, HPA and `AUTHZ_POLICY_ADMIN_*` keys alone.
- **Old profiles fail instead of being ignored:** the chart's root schema allows unknown keys. So an install upgrading with its own copy of an old profile would have rendered without any error and dropped to the chart defaults; for the old prod profile that means a 13Gi memory limit becomes 700Mi. I added a check to `authz-agent.validateValues` in `_helpers.tpl`, next to the existing ADR-0080 one. If any old key is set, the render fails with, for example: `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT) … Move each value to its new key and drop the old one`. I also updated the ADR-0080 message, which pointed operators to the old names.
- **`deployment.yaml`:** the four fields are now written as `{{ required "<KEY> must be set: …" .Values.<KEY> | quote }}` instead of being pasted between hand-written quotes. An unset or null key now fails the render and names the key. Before, it rendered `''`, which the API server rejects; plain `quote` would have rendered null, which silently means "no limit".
- **Tests added to `test/scripts/test-chart-render.sh`:** they read the rendered YAML through Helm's own parser.
  - The defaults, the dev profile and the prod profile each give the expected sizes.
  - Values set the way a platform profile would (including an integer CPU) reach the container.
  - Each old key fails with the new message.
  - Each new key set to null fails with its `required` message.
  - Each new key set to `true` is rejected by the schema.
  - I disabled the new check temporarily and confirmed the four old-key tests then fail.
- **Before vs after:** with the defaults, dev and prod (and also with policy-admin, HPA or the Kubernetes service-account token turned on), the parsed render is identical to the base commit's. The only exception is the randomly generated Secret token, which differs between any two renders. The skill's chart checker finds nothing new. The four quoting findings on the lines I rewrote are gone.

**Release note this needs (there is no changelog in the repo, so it goes in the PR description):**
- **Breaking:** `AUTHZ_AGENT_CPU_REQUEST`, `AUTHZ_AGENT_CPU_LIMIT`, `AUTHZ_AGENT_MEM_REQUEST` and `AUTHZ_AGENT_MEM_LIMIT` are now `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. A values file that still sets an old key fails the upgrade and names its replacement. To fix it, rename the keys in your own profile copies.
- **`--reuse-values` upgrades:** the old chart's defaults set the old keys, so every install upgrading with `--reuse-values` will fail, including installs that never set them. Use `--reset-then-reuse-values` instead. If you did set the old keys, use `--reset-values` with your corrected values files.
- **Silent change to check:** if Cloud-Deployer already passes the platform's `CPU_*` / `MEMORY_*` values to every service, installs that never set the old keys will now get the platform's sizing instead of the chart's 350m/400m/364Mi/700Mi. The chart can't detect this. Whoever owns the deployer side should confirm what those installs will receive.

**Proposed, not done:**
- **Ephemeral-storage lines:** the two `ephemeral-storage` lines right next to my change still paste values between hand-written quotes, and so does `AUTHZ_POLICY_ADMIN_*` in `authz-policy-admin.yaml`. They are among the checker's existing findings, which I left alone because they were out of scope. Switching them to `| quote` would be a quick follow-up.
- **`authz-policy-admin` naming:** its resource keys are still `AUTHZ_POLICY_ADMIN_*_MEM_*` rather than `*_MEMORY_*`. That is a second component, so it has no platform equivalent to rename to. I left them as they are.
