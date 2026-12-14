I renamed the four sizing keys to `CPU_REQUEST`, `CPU_LIMIT`, `MEMORY_REQUEST` and `MEMORY_LIMIT`. An install that still sets an old name now fails the render and names the new key. `test/scripts/test-chart-render.sh` passes with the new cases, and both resource profiles render. There is no cluster, so nothing was installed.

**What changed (`helm-templates/authz-agent`)**
- **Renamed keys:** `values.yaml`, `values.schema.json` (key, `$id` and title) and `resource-profiles/dev.yaml` and `prod.yaml`. The numbers are unchanged. The ephemeral-storage keys and the autoscaler keys are untouched.
- **Template:** the four lines in `templates/deployment.yaml` now read the new keys and render through `toJson`. They were hand-quoted `'{{ … }}'` before. For the strings in the profiles, such as `"15"` and `7500m`, the output is the same quantity.
- **Old names fail:** `values.schema.json` leaves the root open (`additionalProperties: true`), so I extended `authz-agent.validateValues` in `_helpers.tpl`. A values file or profile that sets an old `AUTHZ_AGENT_*` name fails with `AUTHZ_AGENT_MEM_LIMIT (now MEMORY_LIMIT)`. Without that guard, an install keeping its old prod profile would silently drop from 13Gi to the 700Mi default.
- **Message text:** the existing "one container" message in the same helper now lists the new names.
- **Tests:** `test/scripts/test-chart-render.sh` has new checks that:
  - each new key reaches the container's requests or limits;
  - each old key fails and names its replacement;
  - the dev and prod profiles render.

**Upgrade impact (breaking)**
- Every install that carries its own copy of a resource profile fails on upgrade until it renames the four keys.
- A `--reuse-values` upgrade keeps the old keys and fails too. Those installs need `--reset-then-reuse-values` with corrected files, or `--reset-values`. The failure message says so.
- This needs a release note naming the four keys and the old and new behaviour. I did not write one.

**Not done / proposed**
- **Release note:** as above.
- **Backward-compatible alternative:** I chose failing over reading the old names as a fallback, because the repo already does this for removed keys. If you want a softer migration, the helper could map old to new for one release instead.
- **`check-chart.mjs` findings:** it reports findings in `_helpers.tpl`, such as `quoted-interpolation` and `printf-verb`, and in the other `'{{ … }}'` lines of `deployment.yaml`, including the ephemeral-storage ones I was told to leave. I did not touch them. I only listed the first lines of its output. I did not run it on the base commit, so I can't say which findings existed before this change.
- **Not committed:** as you asked.
