I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and didn't commit. HEAD is still `3f8de35`.

**What changed (4 files):**
- `charts/catalog/templates/deployment.yaml`: `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds`.
- `charts/catalog/values.yaml`: the key is renamed; the default is still `300` and the comment is unchanged (it already gives the unit, when to lower it, and the metric to watch).
- `charts/catalog/values.schema.json`: the property is renamed, and `ttlSeconds` is now in `required` under `cache`.
- `CHANGELOG.md`: the Unreleased entry names the new key.

**One change beyond the rename:** I made `ttlSeconds` required. Before this, `--set cache.ttl=null` removed the key before the schema check. `int64` then turned the missing key into `0`, so the pod got `CACHE_TTL_SECONDS="0"` even though the schema says `minimum: 1`. Now that render fails with `at '/cache': missing property 'ttlSeconds'`. This only affects someone who sets the key to null on purpose, because `values.yaml` supplies 300.

**Checks I ran (`helm` v4.3.0, no cluster):**
- `helm lint` passes, and the skill's `check-chart.mjs` finds nothing on this change or on `v1.4.0`.
- The default renders `"300"`. Setting `ttlSeconds=60` changes only that env value. `1000000` from a values file renders as `"1000000"`, not `1e+06`.
- The schema rejects `null` (missing property), `"2s"` (wrong type) and `0` (below the minimum), and each error names the key.
- A values file that still sets `cache.ttl` is silently ignored and the pod gets 300. That's because `cache` has no `additionalProperties: false`. I left it open because `cache.ttl` was never released, so no install from 1.4.0 can be setting it. Closing `cache` would also make upgrades fail for anyone with other unknown keys under `cache`.

**Not fixed (already in 1.4.0, not touched by this PR):** `cache.size` has the same null-renders-`0` problem, since it isn't in `required`. It's worth a separate issue.

---

**Message for the reviewer:**

> Renamed `cache.ttl` → `cache.ttlSeconds` in the template, `values.yaml`, the schema, and the changelog entry. The old key was never released (1.4.0 doesn't have it), so I didn't add a guard for it.
>
> I also listed `ttlSeconds` in `required` under `cache`. Without it, `--set cache.ttlSeconds=null` drops the key before the schema check, and the template renders `CACHE_TTL_SECONDS="0"`, getting past `minimum: 1`. Now that render fails and names the key. If the service has its own default TTL and we'd rather fall back to it, I can switch to an `["integer", "null"]` type and leave the env entry out when the key is unset.
>
> Checked with `helm lint` and the chart checker, plus renders of the default, a changed value, a 1000000 value from a values file, and null, string and 0 values (each rejected, naming the key). `cache.size` has the same null-renders-0 issue, but that's in 1.4.0 already, so I'll open a separate issue instead of changing it here.
